"""
Operators for Blender LLM Assistant
Handles user actions and orchestrates LLM communication and code execution.
Author: Suryansh (https://github.com/suryansh00001)"""

import bpy
from bpy.types import Operator
from . import llm_client
from . import executor
from . import config


class LLM_OT_SendPrompt(Operator):
    """Send prompt to LLM and execute the generated Blender Python code"""
    bl_idname = "llm.send_prompt"
    bl_label = "Generate & Execute"
    bl_description = "Send prompt to LLM, generate code, and execute it"
    bl_options = {'REGISTER', 'UNDO'}
    
    def execute(self, context):
        scene = context.scene
        user_prompt = scene.llm_prompt.strip()
        
        # Validate input
        if not user_prompt:
            self.report({'WARNING'}, "Please enter a prompt")
            return {'CANCELLED'}
        
        # Validate API configuration
        if not config.is_api_configured(scene.llm_api_provider):
            self.report({'ERROR'}, "API key not configured. Check system console for details.")
            config.print_config_instructions(scene.llm_api_provider)
            return {'CANCELLED'}
        
        try:
            # Send prompt to LLM
            self.report({'INFO'}, "Sending prompt to LLM...")
            generated_code = llm_client.send_to_llm(
                user_prompt=user_prompt,
                api_provider=scene.llm_api_provider
            )
            
            # Store generated code
            scene.llm_response = generated_code
            
            # If show code is enabled, don't execute automatically
            if scene.llm_show_code:
                self.report({'INFO'}, "Code generated. Review it and click 'Execute Code' to run.")
                return {'FINISHED'}
            
            # Validate and execute code
            self.report({'INFO'}, "Executing generated code...")
            executor.execute_code(generated_code, context)
            
            self.report({'INFO'}, "✓ Command executed successfully")
            return {'FINISHED'}
        
        except llm_client.LLMAPIError as e:
            self.report({'ERROR'}, f"API Error: {str(e)}")
            return {'CANCELLED'}
        
        except executor.CodeValidationError as e:
            self.report({'ERROR'}, f"Code Validation Failed: {str(e)}")
            return {'CANCELLED'}
        
        except executor.CodeExecutionError as e:
            self.report({'ERROR'}, f"Execution Error: {str(e)}")
            return {'CANCELLED'}
        
        except Exception as e:
            self.report({'ERROR'}, f"Unexpected error: {str(e)}")
            print(f"[LLM Addon] Unexpected error: {e}")
            import traceback
            traceback.print_exc()
            return {'CANCELLED'}


class LLM_OT_ExecuteCode(Operator):
    """Execute the currently generated code"""
    bl_idname = "llm.execute_code"
    bl_label = "Execute Code"
    bl_description = "Execute the generated code shown in the response box"
    bl_options = {'REGISTER', 'UNDO'}
    
    def execute(self, context):
        scene = context.scene
        code = scene.llm_response.strip()
        
        if not code:
            self.report({'WARNING'}, "No code to execute. Generate code first.")
            return {'CANCELLED'}
        
        try:
            self.report({'INFO'}, "Executing code...")
            executor.execute_code(code, context)
            self.report({'INFO'}, "✓ Code executed successfully")
            return {'FINISHED'}
        
        except executor.CodeValidationError as e:
            self.report({'ERROR'}, f"Validation Failed: {str(e)}")
            return {'CANCELLED'}
        
        except executor.CodeExecutionError as e:
            self.report({'ERROR'}, f"Execution Error: {str(e)}")
            return {'CANCELLED'}
        
        except Exception as e:
            self.report({'ERROR'}, f"Error: {str(e)}")
            import traceback
            traceback.print_exc()
            return {'CANCELLED'}


class LLM_OT_ClearPrompt(Operator):
    """Clear the prompt text box"""
    bl_idname = "llm.clear_prompt"
    bl_label = "Clear"
    bl_description = "Clear the prompt input"
    bl_options = {'INTERNAL'}
    
    def execute(self, context):
        context.scene.llm_prompt = ""
        return {'FINISHED'}


class LLM_OT_ClearResponse(Operator):
    """Clear the generated code"""
    bl_idname = "llm.clear_response"
    bl_label = "Clear Code"
    bl_description = "Clear the generated code"
    bl_options = {'INTERNAL'}
    
    def execute(self, context):
        context.scene.llm_response = ""
        return {'FINISHED'}


class LLM_OT_CopyCode(Operator):
    """Copy generated code to clipboard"""
    bl_idname = "llm.copy_code"
    bl_label = "Copy Code"
    bl_description = "Copy the generated code to clipboard"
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
    """Test API configuration and show debug info"""
    bl_idname = "llm.test_config"
    bl_label = "Test Configuration"
    bl_description = "Test if API key is configured correctly"
    bl_options = {'INTERNAL'}
    
    def execute(self, context):
        scene = context.scene
        provider = scene.llm_api_provider
        
        print("\n" + "="*70)
        print("CONFIGURATION TEST")
        print("="*70)
        
        # Test addon access
        print(f"\n1. Testing addon access...")
        try:
            addon_prefs = context.preferences.addons.get('addon')
            if addon_prefs:
                print(f"   ✓ Addon found: {addon_prefs}")
                if hasattr(addon_prefs, 'preferences'):
                    print(f"   ✓ Preferences accessible")
                    prefs = addon_prefs.preferences
                    
                    # Show what we can read
                    if provider == 'GEMINI':
                        key = prefs.gemini_api_key
                        model = prefs.gemini_model
                        print(f"   Provider: GEMINI")
                        print(f"   API Key: {'*' * 10 if key else 'NOT SET'} ({len(key) if key else 0} chars)")
                        print(f"   Model: {model}")
                    elif provider == 'OPENAI':
                        key = prefs.openai_api_key
                        model = prefs.openai_model
                        print(f"   Provider: OPENAI")
                        print(f"   API Key: {'*' * 10 if key else 'NOT SET'} ({len(key) if key else 0} chars)")
                        print(f"   Model: {model}")
                    elif provider == 'ANTHROPIC':
                        key = prefs.anthropic_api_key
                        model = prefs.anthropic_model
                        print(f"   Provider: ANTHROPIC")
                        print(f"   API Key: {'*' * 10 if key else 'NOT SET'} ({len(key) if key else 0} chars)")
                        print(f"   Model: {model}")
                else:
                    print(f"   ✗ Preferences not accessible")
            else:
                print(f"   ✗ Addon 'addon' not found")
                print(f"   Available addons: {list(context.preferences.addons.keys())}")
        except Exception as e:
            print(f"   ✗ Error: {e}")
        
        # Test config functions
        print(f"\n2. Testing config.get_api_key()...")
        api_key = config.get_api_key(provider)
        if api_key:
            print(f"   ✓ API key found: {'*' * 10} ({len(api_key)} chars)")
            self.report({'INFO'}, f"✓ API key configured ({len(api_key)} chars)")
        else:
            print(f"   ✗ No API key found")
            self.report({'ERROR'}, "✗ API key NOT configured")
        
        print(f"\n3. Testing config.get_model_name()...")
        model = config.get_model_name(provider)
        print(f"   Model: {model}")
        
        print(f"\n4. Testing config.is_api_configured()...")
        is_configured = config.is_api_configured(provider)
        print(f"   Result: {is_configured}")
        
        print("\n" + "="*70 + "\n")
        
        if is_configured:
            self.report({'INFO'}, "✓ Configuration is valid!")
        else:
            self.report({'ERROR'}, "✗ Configuration incomplete - check console")
        
        return {'FINISHED'}


# List of all operator classes
classes = (
    LLM_OT_SendPrompt,
    LLM_OT_ExecuteCode,
    LLM_OT_ClearPrompt,
    LLM_OT_ClearResponse,
    LLM_OT_CopyCode,
    LLM_OT_TestConfig,
)


def register():
    """Register all operator classes"""
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    """Unregister all operator classes"""
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
