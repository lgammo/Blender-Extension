"""
Blender LLM Assistant Addon
Generates and executes Blender Python code from natural language prompts using LLM.
"""

bl_info = {
    "name": "Blender LLM Assistant",
    "author": "Your Name",
    "version": (1, 0, 0),
    "blender": (3, 0, 0),
    "location": "View3D > Sidebar > LLM",
    "description": "AI-powered assistant for Blender using LLM",
    "category": "3D View",
    "warning": "Executes AI-generated code - use with caution",
    "doc_url": "https://github.com/yourusername/blender-llm-addon",
    "tracker_url": "https://github.com/yourusername/blender-llm-addon/issues",
}

import bpy
from bpy.props import StringProperty, BoolProperty, EnumProperty

# Import addon modules
from . import operators
from . import panels
from . import config

# List of all modules to register
modules = (
    operators,
    panels,
)


def register():
    """Register all addon classes and properties"""
    # Register all modules
    for module in modules:
        module.register()
    
    # Register scene properties for addon state
    bpy.types.Scene.llm_prompt = StringProperty(
        name="Prompt",
        description="Enter your natural language command for Blender",
        default="",
        maxlen=1024,
    )
    
    bpy.types.Scene.llm_response = StringProperty(
        name="Response",
        description="Generated code from LLM",
        default="",
    )
    
    bpy.types.Scene.llm_show_code = BoolProperty(
        name="Show Generated Code",
        description="Display the generated code before execution",
        default=False,
    )
    
    bpy.types.Scene.llm_api_provider = EnumProperty(
        name="API Provider",
        description="Choose your LLM API provider",
        items=[
            ('OPENAI', "OpenAI", "Use OpenAI API (GPT-4, GPT-3.5)"),
            ('ANTHROPIC', "Anthropic", "Use Anthropic API (Claude)"),
            ('CUSTOM', "Custom", "Use custom API endpoint"),
        ],
        default='OPENAI',
    )
    
    print("Blender LLM Assistant registered successfully")


def unregister():
    """Unregister all addon classes and properties"""
    # Delete scene properties
    del bpy.types.Scene.llm_api_provider
    del bpy.types.Scene.llm_show_code
    del bpy.types.Scene.llm_response
    del bpy.types.Scene.llm_prompt
    
    # Unregister all modules in reverse order
    for module in reversed(modules):
        module.unregister()
    
    print("Blender LLM Assistant unregistered")


if __name__ == "__main__":
    register()
