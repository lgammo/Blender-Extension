import bpy

def execute_code(code_string):
    """
    Execute Python code in Blender's context.
    
    Args:
        code_string (str): Python code to execute
    """
    try:
        # Create a namespace with bpy available
        namespace = {
            'bpy': bpy,
            '__name__': '__main__',
        }
        
        # Execute the code
        exec(code_string, namespace)
        
    except Exception as e:
        raise Exception(f"Code execution failed: {str(e)}")

def validate_code(code_string):
    """
    Validate Python code before execution.
    
    Args:
        code_string (str): Python code to validate
        
    Returns:
        bool: True if valid, False otherwise
    """
    try:
        compile(code_string, '<string>', 'exec')
        return True
    except SyntaxError:
        return False
