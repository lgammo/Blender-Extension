import os
from . import config

def send_to_llm(user_prompt):
    """
    Send a prompt to the LLM API and return the response.
    
    Args:
        user_prompt (str): The user's prompt
        
    Returns:
        str: The LLM's response containing Python code
    """
    # Load system prompt
    system_prompt = load_system_prompt()
    
    # TODO: Implement actual LLM API call
    # This is a placeholder implementation
    
    api_key = config.get_api_key()
    if not api_key:
        raise Exception("API key not configured")
    
    # Example: Using OpenAI API, Anthropic, or other LLM services
    # response = call_llm_api(system_prompt, user_prompt, api_key)
    
    # Placeholder response
    response = "# Example response\nimport bpy\nbpy.ops.mesh.primitive_cube_add()"
    
    return response

def load_system_prompt():
    """Load the system prompt from file"""
    import os
    addon_dir = os.path.dirname(os.path.dirname(__file__))
    prompt_path = os.path.join(addon_dir, "prompts", "system_prompt.txt")
    
    try:
        with open(prompt_path, 'r') as f:
            return f.read()
    except FileNotFoundError:
        return "You are a Blender Python API expert. Generate valid Python code for Blender."
