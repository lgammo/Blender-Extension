import os

# Configuration settings for the LLM addon

def get_api_key():
    """
    Get the API key from environment variable.
    
    Returns:
        str: API key or None
    """
    return os.environ.get('LLM_API_KEY')

def get_api_endpoint():
    """
    Get the API endpoint URL.
    
    Returns:
        str: API endpoint URL
    """
    return os.environ.get('LLM_API_ENDPOINT', 'https://api.openai.com/v1')

def get_model_name():
    """
    Get the model name to use.
    
    Returns:
        str: Model name
    """
    return os.environ.get('LLM_MODEL', 'gpt-4')

# Default settings
DEFAULT_TEMPERATURE = 0.7
DEFAULT_MAX_TOKENS = 2000
