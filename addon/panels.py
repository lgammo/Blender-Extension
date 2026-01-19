import bpy

class LLM_PT_MainPanel(bpy.types.Panel):
    """Main panel for LLM Assistant"""
    bl_label = "LLM Assistant"
    bl_idname = "LLM_PT_main_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'LLM'
    
    def draw(self, context):
        layout = self.layout
        scene = context.scene
        
        layout.label(text="AI Assistant for Blender")
        
        # Prompt input
        row = layout.row()
        row.prop(scene, "llm_prompt", text="")
        
        # Send button
        row = layout.row()
        row.scale_y = 2.0
        row.operator("llm.send_prompt", text="Execute", icon='PLAY')

def register():
    bpy.utils.register_class(LLM_PT_MainPanel)

def unregister():
    bpy.utils.unregister_class(LLM_PT_MainPanel)
