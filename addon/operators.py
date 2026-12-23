"""
Operators for Blender LLM Assistant.
Network requests run in a worker; Blender operations stay on the main thread.
Author: Suryansh (https://github.com/suryansh00001)
"""

import threading
import traceback
from queue import Empty, Queue

import bpy
from bpy.types import Operator
from . import llm_client, executor, config


_active_operator = None


def _generate_code(results, prompt, provider, api_config):
    """Publish to a request-local queue without accessing Blender state."""
    try:
        code = llm_client.send_to_llm(
            user_prompt=prompt, api_provider=provider, api_config=api_config
        )
        if not isinstance(code, str) or not code.strip():
            raise llm_client.LLMAPIError("LLM returned empty code")
        results.put((code, None))
    except Exception as error:
        traceback.print_exc()
        results.put((None, str(error)))


def _execute_code(operator, context, code):
    try:
        executor.execute_code(code, context)
        operator.report({'INFO'}, "Code executed successfully")
        return {'FINISHED'}
    except executor.CodeValidationError as error:
        operator.report({'ERROR'}, f"Code Validation Failed: {error}")
    except executor.CodeExecutionError as error:
        operator.report({'ERROR'}, f"Execution Error: {error}")
    except Exception as error:
        traceback.print_exc()
        operator.report({'ERROR'}, f"Unexpected error: {error}")
    return {'CANCELLED'}


class LLM_OT_SendPrompt(Operator):
    """Generate code without consuming viewport navigation events"""
    bl_idname = "llm.send_prompt"
    bl_label = "Generate & Execute"
    bl_description = "Generate code in the background; Escape discards the request"
    bl_options = {'REGISTER', 'UNDO'}

    _timer = None

    def cancel(self, context):
        global _active_operator
        if self._timer is not None:
            self._window_manager.event_timer_remove(self._timer)
            self._timer = None
        if _active_operator is self:
            _active_operator = None

    def modal(self, context, event):
        if event.type == 'ESC' and event.value == 'PRESS':
            self.cancel(context)
            self.report({'INFO'}, "Request cancelled; any late response will be ignored")
            return {'CANCELLED'}

        # RUNNING_MODAL alone consumes mouse/keyboard events, blocking navigation.
        if event.type != 'TIMER':
            return {'PASS_THROUGH'}

        try:
            code, error = self._results.get_nowait()
        except Empty:
            return {'PASS_THROUGH'}

        try:
            if error is not None:
                self.report({'ERROR'}, f"LLM Error: {error}")
                return {'CANCELLED'}

            if context.scene != self._scene:
                self.report({'ERROR'}, "Scene changed; generated code was not executed")
                return {'CANCELLED'}

            self._scene.llm_response = code
            if self._show_code:
                self.report({'INFO'}, "Code generated. Review it and click Execute Code.")
                return {'FINISHED'}

            return _execute_code(self, context, code)
        except Exception as error:
            traceback.print_exc()
            self.report({'ERROR'}, f"Unexpected error: {error}")
            return {'CANCELLED'}
        finally:
            self.cancel(context)

    def execute(self, context):
        global _active_operator
        if _active_operator is not None:
            self.report({'WARNING'}, "A request is already running; Escape cancels it")
            return {'CANCELLED'}

        scene = context.scene
        prompt = scene.llm_prompt.strip()
        if not prompt:
            self.report({'WARNING'}, "Please enter a prompt")
            return {'CANCELLED'}
        if context.window is None:
            self.report({'ERROR'}, "Run this operator from a Blender window")
            return {'CANCELLED'}

        try:
            provider = scene.llm_api_provider
            if not config.is_api_configured(provider):
                self.report({'ERROR'}, "API key not configured. Check the system console.")
                config.print_config_instructions(provider)
                return {'CANCELLED'}

            # Preferences are Blender data: snapshot them before starting the worker.
            api_config = config.get_config_dict(provider)
            self._scene = scene
            self._show_code = scene.llm_show_code
            self._results = Queue()
            self._window_manager = context.window_manager
            self._timer = self._window_manager.event_timer_add(
                0.1, window=context.window
            )
            self._window_manager.modal_handler_add(self)
            _active_operator = self
            threading.Thread(
                target=_generate_code,
                args=(self._results, prompt, provider, api_config),
                daemon=True,
            ).start()
        except Exception as error:
            self.cancel(context)
            traceback.print_exc()
            self.report({'ERROR'}, f"Could not start LLM request: {error}")
            return {'CANCELLED'}

        self.report({'INFO'}, "Waiting for LLM... Navigate normally; Escape cancels")
        return {'RUNNING_MODAL'}


class LLM_OT_ExecuteCode(Operator):
    """Validate and execute the code shown in the preview"""
    bl_idname = "llm.execute_code"
    bl_label = "Execute Code"
    bl_description = "Execute the generated code shown in the response box"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        if _active_operator is not None:
            self.report({'WARNING'}, "Wait for the current request or cancel it first")
            return {'CANCELLED'}
        code = context.scene.llm_response.strip()
        if not code:
            self.report({'WARNING'}, "No code to execute. Generate code first.")
            return {'CANCELLED'}
        return _execute_code(self, context, code)


class LLM_OT_ClearPrompt(Operator):
    bl_idname = "llm.clear_prompt"
    bl_label = "Clear"
    bl_options = {'INTERNAL'}

    def execute(self, context):
        context.scene.llm_prompt = ""
        return {'FINISHED'}


class LLM_OT_ClearResponse(Operator):
    bl_idname = "llm.clear_response"
    bl_label = "Clear Code"
    bl_options = {'INTERNAL'}

    def execute(self, context):
        context.scene.llm_response = ""
        return {'FINISHED'}


class LLM_OT_CopyCode(Operator):
    bl_idname = "llm.copy_code"
    bl_label = "Copy Code"
    bl_options = {'INTERNAL'}

    def execute(self, context):
        code = context.scene.llm_response
        if not code:
            self.report({'WARNING'}, "No code to copy")
            return {'CANCELLED'}
        context.window_manager.clipboard = code
        self.report({'INFO'}, "Code copied to clipboard")
        return {'FINISHED'}


class LLM_OT_TestConfig(Operator):
    bl_idname = "llm.test_config"
    bl_label = "Test Configuration"

    def execute(self, context):
        provider = context.scene.llm_api_provider
        if config.is_api_configured(provider):
            self.report({'INFO'}, f"{provider} API is configured")
        else:
            self.report({'ERROR'}, f"{provider} API is not configured; check the console")
            config.print_config_instructions(provider)
        return {'FINISHED'}


classes = (
    LLM_OT_SendPrompt,
    LLM_OT_ExecuteCode,
    LLM_OT_ClearPrompt,
    LLM_OT_ClearResponse,
    LLM_OT_CopyCode,
    LLM_OT_TestConfig,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    if _active_operator is not None:
        _active_operator.cancel(bpy.context)
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
