import importlib.util
from pathlib import Path
from queue import Queue
import sys
import threading
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import Mock, patch


ADDON = Path(__file__).resolve().parents[1] / "addon"


def load_module(name, filename):
    spec = importlib.util.spec_from_file_location(name, ADDON / filename)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class Operator:
    def report(self, level, message):
        self.reports = getattr(self, "reports", []) + [(level, message)]


class AsyncOperatorTests(unittest.TestCase):
    def setUp(self):
        self.main_thread = threading.get_ident()
        package = ModuleType("test_addon")
        package.__path__ = [str(ADDON)]
        bpy = ModuleType("bpy")
        bpy_types = ModuleType("bpy.types")
        bpy_types.Operator = Operator
        self.config = ModuleType("test_addon.config")
        self.config.is_api_configured = Mock(return_value=True)
        self.config.get_config_dict = Mock(return_value={"api_key": "test-key"})
        self.config.print_config_instructions = Mock()
        self.client = ModuleType("test_addon.llm_client")
        self.client.LLMAPIError = type("LLMAPIError", (Exception,), {})
        self.client.send_to_llm = Mock(return_value="bpy.ops.mesh.primitive_cube_add()")
        self.executor = ModuleType("test_addon.executor")
        self.executor.CodeValidationError = type("CodeValidationError", (Exception,), {})
        self.executor.CodeExecutionError = type("CodeExecutionError", (Exception,), {})
        self.executor.execute_code = Mock()
        self.modules = patch.dict(sys.modules, {
            "bpy": bpy, "bpy.types": bpy_types, "test_addon": package,
            "test_addon.config": self.config,
            "test_addon.llm_client": self.client,
            "test_addon.executor": self.executor,
        })
        self.modules.start()
        self.addCleanup(self.modules.stop)
        self.ops = load_module("test_addon.operators", "operators.py")
        self.scene = SimpleNamespace(
            llm_prompt="Create a cube", llm_api_provider="OPENAI",
            llm_response="", llm_show_code=False,
        )
        self.wm = SimpleNamespace(
            event_timer_add=Mock(return_value=object()),
            event_timer_remove=Mock(), modal_handler_add=Mock(),
        )
        self.context = SimpleNamespace(
            scene=self.scene, window=object(), window_manager=self.wm,
        )
        self.timer_event = SimpleNamespace(type="TIMER", value="NOTHING")

    def start_request(self):
        operator = self.ops.LLM_OT_SendPrompt()
        self.assertEqual(operator.execute(self.context), {'RUNNING_MODAL'})
        return operator

    def wait_for_result(self, operator):
        result = operator._results.get(timeout=2)
        operator._results.put(result)

    def test_wait_passes_navigation_and_input_through(self):
        operator = self.ops.LLM_OT_SendPrompt()
        operator._results = Queue()
        for event_type in ("MIDDLEMOUSE", "MOUSEMOVE", "WHEELUPMOUSE", "A", "TIMER"):
            event = SimpleNamespace(type=event_type, value="PRESS")
            self.assertEqual(operator.modal(self.context, event), {'PASS_THROUGH'})

    def test_request_returns_while_network_is_waiting(self):
        started = threading.Event()
        release = threading.Event()
        done = threading.Event()

        def network(**kwargs):
            try:
                self.assertNotEqual(threading.get_ident(), self.main_thread)
                self.assertEqual(kwargs["api_config"], {"api_key": "test-key"})
                started.set()
                if not release.wait(2):
                    raise TimeoutError("Test did not release network worker")
                return "bpy.ops.mesh.primitive_cube_add()"
            finally:
                done.set()

        self.client.send_to_llm.side_effect = network
        operator = self.start_request()
        try:
            self.assertTrue(started.wait(2))
            self.assertFalse(done.is_set())
            self.assertEqual(operator.modal(self.context, self.timer_event), {'PASS_THROUGH'})
            self.config.get_config_dict.assert_called_once_with("OPENAI")
        finally:
            release.set()
            self.assertTrue(done.wait(2))
        self.wait_for_result(operator)
        self.executor.execute_code.side_effect = lambda *args: self.assertEqual(
            threading.get_ident(), self.main_thread
        )
        self.assertEqual(operator.modal(self.context, self.timer_event), {'FINISHED'})
        self.wm.event_timer_remove.assert_called_once()

    def test_consecutive_requests_have_independent_results(self):
        self.client.send_to_llm.side_effect = ["first_code = 1", "second_code = 2"]
        for expected in ("first_code = 1", "second_code = 2"):
            operator = self.start_request()
            self.wait_for_result(operator)
            self.assertEqual(operator.modal(self.context, self.timer_event), {'FINISHED'})
            self.executor.execute_code.assert_called_with(expected, self.context)
        self.assertEqual(self.wm.event_timer_remove.call_count, 2)

    def test_preview_then_manual_execution(self):
        self.scene.llm_show_code = True
        operator = self.start_request()
        self.wait_for_result(operator)
        self.assertEqual(operator.modal(self.context, self.timer_event), {'FINISHED'})
        self.executor.execute_code.assert_not_called()
        self.assertTrue(self.scene.llm_response)
        self.assertEqual(
            self.ops.LLM_OT_ExecuteCode().execute(self.context), {'FINISHED'}
        )
        self.executor.execute_code.assert_called_once_with(
            self.scene.llm_response, self.context
        )

    def test_cancelled_reply_cannot_contaminate_next_request(self):
        first = self.start_request()
        self.wait_for_result(first)
        old_results = first._results
        escape = SimpleNamespace(type="ESC", value="PRESS")
        self.assertEqual(first.modal(self.context, escape), {'CANCELLED'})
        self.client.send_to_llm.return_value = "new_code = 2"
        second = self.start_request()
        self.wait_for_result(second)
        old_results.put(("stale_code = 1", None))
        self.assertEqual(second.modal(self.context, self.timer_event), {'FINISHED'})
        self.executor.execute_code.assert_called_once_with("new_code = 2", self.context)

    def test_overlapping_request_is_rejected(self):
        first = self.start_request()
        self.assertEqual(
            self.ops.LLM_OT_SendPrompt().execute(self.context), {'CANCELLED'}
        )
        self.wait_for_result(first)
        first.cancel(self.context)

    def test_empty_response_and_api_error_are_reported_and_cleaned_up(self):
        for result in ("", RuntimeError("Network unavailable")):
            self.client.send_to_llm.side_effect = None
            self.client.send_to_llm.return_value = result
            if isinstance(result, Exception):
                self.client.send_to_llm.side_effect = result
            with patch.object(self.ops.traceback, "print_exc"):
                operator = self.start_request()
                self.wait_for_result(operator)
            self.assertEqual(operator.modal(self.context, self.timer_event), {'CANCELLED'})
            self.assertEqual(operator.reports[-1][0], {'ERROR'})
            self.assertIsNone(self.ops._active_operator)
        self.executor.execute_code.assert_not_called()
        self.assertEqual(self.wm.event_timer_remove.call_count, 2)

    def test_validation_failure_cleans_up(self):
        self.executor.execute_code.side_effect = self.executor.CodeValidationError("Blocked")
        operator = self.start_request()
        self.wait_for_result(operator)
        self.assertEqual(operator.modal(self.context, self.timer_event), {'CANCELLED'})
        self.assertIn("Code Validation Failed", operator.reports[-1][1])
        self.assertIsNone(self.ops._active_operator)
        self.wm.event_timer_remove.assert_called_once()

    def test_client_snapshot_does_not_read_blender_preferences(self):
        self.config.DEBUG_MODE = True
        self.config.APIProvider = SimpleNamespace(
            OPENAI="OPENAI", ANTHROPIC="ANTHROPIC", GEMINI="GEMINI", CUSTOM="CUSTOM",
        )
        self.config.is_api_configured.side_effect = AssertionError("Worker read preferences")
        self.config.get_config_dict.side_effect = AssertionError("Worker read preferences")
        client = load_module("test_addon.llm_client", "llm_client.py")
        snapshot = {"api_key": "test-key", "model": "test-model"}
        with patch.object(client, "HTTP_CLIENT", "requests"), \
                patch.object(client, "load_system_prompt", return_value="System prompt"), \
                patch.object(client, "_call_openai_api", return_value="code = 1") as send:
            self.assertEqual(client.send_to_llm("Prompt", "OPENAI", snapshot), "code = 1")
            send.assert_called_once_with("System prompt", "Prompt", snapshot)


if __name__ == "__main__":
    unittest.main()
