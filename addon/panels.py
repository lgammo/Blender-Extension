"""
UI Panels for Blender LLM Assistant
Provides user interface in the 3D View sidebar.
Author: Suryansh (https://github.com/suryansh00001)"""

import bpy
from bpy.types import Panel


# ============================================================================
# Main Panel
# ============================================================================

class LLM_PT_MainPanel(Panel):
    """Main panel for LLM Assistant in 3D View sidebar"""
    bl_label = "LLM Assistant"
    bl_idname = "LLM_PT_main_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'LLM'
    
    def draw(self, context):
        layout = self.layout
        scene = context.scene
        
        # Header with icon
        box = layout.box()
        row = box.row()
        row.label(text="AI-Powered Blender Assistant", icon='COMMUNITY')
        
        # API Provider Selection
        layout.separator()
        box = layout.box()
        box.label(text="Configuration:", icon='SETTINGS')
        box.prop(scene, "llm_api_provider", text="Provider")
                # Test config button
        row = box.row()
        row.operator("llm.test_config", text="Test Configuration", icon='INFO')
                # Show code toggle
        box.prop(scene, "llm_show_code", text="Preview Code Before Execution")
        
        # Prompt Input Section
        layout.separator()
        layout.label(text="Enter Your Command:", icon='TOOL_SETTINGS')
        
        # Multi-line text input for prompt
        box = layout.box()
        box.scale_y = 0.8
        col = box.column(align=True)
        
        # Split the text area into multiple rows for better display
        split = col.split(factor=1.0, align=True)
        split.prop(scene, "llm_prompt", text="")
        
        # Action buttons row
        row = layout.row(align=True)
        row.scale_y = 1.5
        
        # Main action button
        if scene.llm_show_code and scene.llm_response:
            row.operator("llm.execute_code", text="Execute Code", icon='PLAY')
        else:
            row.operator("llm.send_prompt", text="Generate & Execute", icon='PLAY')
        
        # Clear button
        row.operator("llm.clear_prompt", text="", icon='X')
        
        # Quick action examples
        layout.separator()
        self._draw_quick_actions(layout)
        
        # Generated code section (if show_code is enabled)
        if scene.llm_show_code:
            layout.separator()
            self._draw_code_preview(layout, scene)


    def _draw_quick_actions(self, layout):
        """Draw quick action examples"""
        box = layout.box()
        box.label(text="Quick Actions:")
        
        col = box.column(align=True)
        col.scale_y = 0.9
        
        examples = [
            ("Create a blue cube at origin", "Add a blue metallic cube"),
            ("Delete all objects", "Clear the scene"),
            ("Add camera looking at origin", "Set up default camera"),
        ]
        
        for i, (example, tooltip) in enumerate(examples):
            row = col.row(align=True)
            op = row.operator("llm.send_prompt", text=example, icon='DOT')
            # Pre-fill the prompt when clicked
            # Note: This requires a separate operator to set the text
            # For simplicity, we'll just show the examples


    def _draw_code_preview(self, layout, scene):
        """Draw generated code preview section"""
        box = layout.box()
        row = box.row()
        row.label(text="Generated Code:", icon='TEXT')
        
        if scene.llm_response:
            # Show code preview (first few lines)
            code_lines = scene.llm_response.split('\n')
            preview_lines = min(5, len(code_lines))
            
            col = box.column(align=True)
            for i in range(preview_lines):
                if i < len(code_lines):
                    # Truncate long lines
                    line = code_lines[i]
                    if len(line) > 40:
                        line = line[:37] + "..."
                    col.label(text=line)
            
            if len(code_lines) > preview_lines:
                col.label(text=f"... ({len(code_lines) - preview_lines} more lines)")
            
            # Action buttons
            row = box.row(align=True)
            row.operator("llm.execute_code", text="Execute", icon='PLAY')
            row.operator("llm.copy_code", text="Copy", icon='COPYDOWN')
            row.operator("llm.clear_response", text="Clear", icon='X')
        else:
            box.label(text="No code generated yet", icon='INFO')


# ============================================================================
# Settings Panel
# ============================================================================

class LLM_PT_SettingsPanel(Panel):
    """Advanced settings panel for LLM Assistant"""
    bl_label = "Advanced Settings"
    bl_idname = "LLM_PT_settings_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'LLM'
    bl_options = {'DEFAULT_CLOSED'}  # Collapsed by default
    
    def draw(self, context):
        layout = self.layout
        scene = context.scene
        
        # Link to preferences
        box = layout.box()
        box.label(text="API Configuration:", icon='PREFERENCES')
        col = box.column(align=True)
        col.label(text="Configure API keys in:")
        col.label(text="Edit → Preferences → Add-ons")
        col.label(text="Search: 'LLM Assistant'")
        row = box.row()
        row.scale_y = 1.5
        row.operator("screen.userpref_show", text="Open Preferences", icon='PREFERENCES')
        
        layout.separator()
        
        # Information box
        box = layout.box()
        box.label(text="Alternative: Environment Variables", icon='SETTINGS')
        
        # Get current provider
        provider = scene.llm_api_provider
        
        col = box.column(align=True)
        col.scale_y = 0.8
        
        if provider == 'OPENAI':
            col.label(text="Required: OPENAI_API_KEY")
            col.label(text="Optional: OPENAI_MODEL")
        elif provider == 'ANTHROPIC':
            col.label(text="Required: ANTHROPIC_API_KEY")
            col.label(text="Optional: ANTHROPIC_MODEL")
        elif provider == 'GEMINI':
            col.label(text="Required: GEMINI_API_KEY")
            col.label(text="Optional: GEMINI_MODEL")
        elif provider == 'CUSTOM':
            col.label(text="Required: CUSTOM_API_KEY")
            col.label(text="Required: CUSTOM_API_ENDPOINT")
        
        # Additional settings info
        box.separator()
        col = box.column(align=True)
        col.scale_y = 0.7
        col.label(text="Other variables:")
        col.label(text="• LLM_TEMPERATURE (0.0-1.0)")
        col.label(text="• LLM_MAX_TOKENS (int)")
        col.label(text="• LLM_TIMEOUT (seconds)")
        col.label(text="• LLM_DEBUG (true/false)")
        
        # Restart note
        layout.separator()
        box = layout.box()
        box.label(text="⚠ Restart Blender after", icon='ERROR')
        box.label(text="  setting environment variables")


# ============================================================================
# Help Panel
# ============================================================================

class LLM_PT_HelpPanel(Panel):
    """Help and examples panel"""
    bl_label = "Help & Examples"
    bl_idname = "LLM_PT_help_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'LLM'
    bl_options = {'DEFAULT_CLOSED'}  # Collapsed by default
    
    def draw(self, context):
        layout = self.layout
        
        # Usage tips
        box = layout.box()
        box.label(text="Usage Tips:", icon='HELP')
        
        col = box.column(align=True)
        col.scale_y = 0.8
        col.label(text="• Use natural language commands")
        col.label(text="• Be specific about properties")
        col.label(text="• Enable 'Preview Code' for safety")
        col.label(text="• Check console for errors")
        
        # Example prompts
        layout.separator()
        box = layout.box()
        box.label(text="Example Prompts:", icon='COMMUNITY')
        
        examples = [
            "Create a red sphere",
            "Add a subdivision modifier",
            "Delete all cubes",
            "Scale selected object by 2",
            "Create camera at (0,0,10)",
            "Add sun light at 45 degrees",
            "Create material with emission",
            "Duplicate selected 5 times",
        ]
        
        col = box.column(align=True)
        col.scale_y = 0.8
        for example in examples:
            col.label(text=f"• {example}")
        
        # Safety notes
        layout.separator()
        box = layout.box()
        box.label(text="Safety Notes:", icon='ERROR')
        
        col = box.column(align=True)
        col.scale_y = 0.8
        col.label(text="✓ AI-generated code is validated")
        col.label(text="✓ File/network access blocked")
        col.label(text="✓ Only Blender operations allowed")
        col.label(text="⚠ Always review code in preview mode")
        col.label(text="⚠ Save your work before use")


# ============================================================================
# Registration
# ============================================================================

classes = (
    LLM_PT_MainPanel,
    LLM_PT_SettingsPanel,
    LLM_PT_HelpPanel,
)


def register():
    """Register all panel classes"""
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    """Unregister all panel classes"""
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
