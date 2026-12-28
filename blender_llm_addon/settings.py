"""Persistence for the selected provider and quick actions."""

import json
import os
from pathlib import Path
import tempfile
import threading
import time
from contextlib import contextmanager

import bpy

if os.name == 'nt':
    import msvcrt
else:
    import fcntl


PROVIDERS = {
    'OPENAI': "OpenAI",
    'ANTHROPIC': "Anthropic",
    'GEMINI': "Google Gemini",
    'CUSTOM': "Custom",
}
MAX_QUICK_ACTION_KEY_LENGTH = 80

_settings_lock = threading.RLock()


class SettingsError(Exception):
    """The addon settings could not be read or saved."""


class QuickActionConflict(SettingsError):
    def __init__(self, current):
        super().__init__("Quick action changed in another instance")
        self.current = current


def legacy_quick_actions(prompts):
    actions = {}
    for prompt in prompts:
        if not isinstance(prompt, str) or not prompt.strip():
            raise SettingsError("Invalid addon settings: invalid quick actions")
        label = " ".join(prompt.split())
        if len(label) > MAX_QUICK_ACTION_KEY_LENGTH:
            label = label[:MAX_QUICK_ACTION_KEY_LENGTH - 3] + "..."
        key = label
        suffix_number = 2
        while key in actions:
            suffix = f" ({suffix_number})"
            key = label[:MAX_QUICK_ACTION_KEY_LENGTH - len(suffix)] + suffix
            suffix_number += 1
        actions[key] = prompt
    return actions


def _settings_path():
    try:
        directory = bpy.utils.user_resource('CONFIG', create=True)
    except (OSError, RuntimeError) as error:
        raise SettingsError(f"Could not access Blender's configuration directory: {error}") from error
    if not directory:
        raise SettingsError("Blender's configuration directory is unavailable")
    return Path(directory) / "blender_llm_assistant.json"


def _read_settings():
    path = _settings_path()
    try:
        with path.open(encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError:
        data = {}
    except (OSError, ValueError) as error:
        raise SettingsError(f"Could not read addon settings: {error}") from error
    if not isinstance(data, dict):
        raise SettingsError("Invalid addon settings: expected an object")
    provider = data.get("provider")
    actions = data.get("quick_actions")
    if provider is not None and (not isinstance(provider, str) or provider not in PROVIDERS):
        raise SettingsError("Invalid addon settings: unknown provider")
    if isinstance(actions, list):
        if any(not isinstance(action, str) or not action.strip() for action in actions):
            raise SettingsError("Invalid addon settings: invalid quick actions")
        data["quick_actions"] = legacy_quick_actions(actions)
    elif actions is not None and (
        not isinstance(actions, dict)
        or any(
            not isinstance(key, str) or not key.strip() or key != key.strip()
            or "\n" in key or "\r" in key or len(key) > MAX_QUICK_ACTION_KEY_LENGTH
            or not isinstance(prompt, str) or not prompt.strip()
            for key, prompt in actions.items()
        )
    ):
        raise SettingsError("Invalid addon settings: invalid quick actions")
    return data


@contextmanager
def _locked_settings():
    path = _settings_path().with_suffix(".lock")
    try:
        with _settings_lock, path.open("a+b") as lock_file:
            if os.name == 'nt':
                lock_file.seek(0, os.SEEK_END)
                if lock_file.tell() == 0:
                    lock_file.write(b'\0')
                    lock_file.flush()
            deadline = time.monotonic() + 5
            while True:
                try:
                    if os.name == 'nt':
                        lock_file.seek(0)
                        msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
                    else:
                        fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except OSError as error:
                    if time.monotonic() >= deadline:
                        raise SettingsError("Timed out waiting for addon settings lock") from error
                    time.sleep(0.05)
            try:
                yield
            finally:
                if os.name == 'nt':
                    lock_file.seek(0)
                    msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)
                else:
                    fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)
    except OSError as error:
        raise SettingsError(f"Could not lock addon settings: {error}") from error


def _write_settings(data):
    path = _settings_path()
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent,
            prefix=".blender_llm_", suffix=".tmp", delete=False,
        ) as file:
            temp_path = file.name
            json.dump(data, file, ensure_ascii=False, indent=2)
        os.replace(temp_path, path)
        temp_path = None
    except (OSError, UnicodeError) as error:
        raise SettingsError(f"Could not save addon settings: {error}") from error
    finally:
        if temp_path is not None:
            try:
                os.unlink(temp_path)
            except FileNotFoundError:
                pass
            except OSError as error:
                raise SettingsError(f"Could not remove temporary addon settings: {error}") from error


def _save_setting(key, value):
    with _locked_settings():
        data = _read_settings()
        data[key] = value
        _write_settings(data)


def get_provider():
    return _read_settings().get("provider")


def save_provider(provider):
    if provider not in PROVIDERS:
        raise SettingsError("Unknown API provider")
    _save_setting("provider", provider)


def get_quick_actions():
    actions = _read_settings().get("quick_actions")
    return None if actions is None else dict(actions)


def save_quick_actions(actions):
    _save_setting("quick_actions", dict(actions))


def update_quick_action(key, value, expected, fallback):
    with _locked_settings():
        data = _read_settings()
        actions = dict(data.get("quick_actions") if data.get("quick_actions") is not None else fallback)
        current = actions.get(key)
        if current != expected:
            raise QuickActionConflict(current)
        if value is None:
            actions.pop(key, None)
        else:
            actions[key] = value
        data["quick_actions"] = actions
        _write_settings(data)
    return current
