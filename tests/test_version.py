import importlib.util
from pathlib import Path
from runpy import run_path
import sys
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import MagicMock, Mock, patch


VERSION_MODULE = Path(__file__).resolve().parents[1] / "blender_llm_addon" / "version.py"
VERSION_API = run_path(str(VERSION_MODULE))


class PreferencesVersionTests(unittest.TestCase):
    def test_preferences_do_not_duplicate_blender_version(self):
        package_name = "preferences_test_addon"
        bpy = ModuleType("bpy")
        props = ModuleType("bpy.props")
        for name in ("StringProperty", "BoolProperty", "EnumProperty",
                     "FloatProperty", "IntProperty", "CollectionProperty"):
            setattr(props, name, Mock())
        types = ModuleType("bpy.types")
        types.AddonPreferences = type("AddonPreferences", (), {})
        types.PropertyGroup = type("PropertyGroup", (), {})
        config = ModuleType(f"{package_name}.config")
        config.DEFAULT_TEMPERATURE = 0.5
        config.DEFAULT_MAX_TOKENS = 100
        config.DEFAULT_TIMEOUT = 30
        modules = {
            "bpy": bpy, "bpy.props": props, "bpy.types": types,
            f"{package_name}.config": config,
            f"{package_name}.operators": ModuleType(f"{package_name}.operators"),
            f"{package_name}.panels": ModuleType(f"{package_name}.panels"),
        }
        spec = importlib.util.spec_from_file_location(
            package_name, VERSION_MODULE.parent / "__init__.py",
            submodule_search_locations=[str(VERSION_MODULE.parent)],
        )
        addon = importlib.util.module_from_spec(spec)
        modules[package_name] = addon
        with patch.dict(sys.modules, modules):
            spec.loader.exec_module(addon)
            layout = MagicMock()
            addon.LLMAddonPreferences.draw(SimpleNamespace(layout=layout), None)
            for label_call in layout.label.call_args_list:
                self.assertFalse(label_call.kwargs.get("text", "").startswith("Version"))


class SemanticVersionTests(unittest.TestCase):
    def test_parses_core_version_and_semver_suffixes(self):
        self.assertEqual(VERSION_API["parse_version"]("1.2.3-rc.1+build.5"), (1, 2, 3))

    def test_rejects_invalid_semver_values(self):
        for version in ("01.2.3", "1.2", "1.2.3-01"):
            with self.subTest(version=version):
                with self.assertRaises(ValueError):
                    VERSION_API["parse_version"](version)


if __name__ == "__main__":
    unittest.main()
