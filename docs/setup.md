# Setup Guide

## Installation

### Prerequisites
- Blender 3.0 or higher
- Python 3.9 or higher
- LLM API key (OpenAI, Anthropic, or other provider)

### Steps

1. **Clone or download the addon**
   ```bash
   git clone <repository-url>
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install the addon in Blender**
   - Open Blender
   - Go to Edit > Preferences > Add-ons
   - Click "Install" and select the `addon` folder
   - Enable the "Blender LLM Assistant" addon

4. **Configure API Key**
   
   Set your LLM API key as an environment variable:
   
   **Windows (PowerShell):**
   ```powershell
   $env:LLM_API_KEY = "your-api-key-here"
   ```
   
   **Linux/Mac:**
   ```bash
   export LLM_API_KEY="your-api-key-here"
   ```

5. **Access the addon**
   - Open the 3D Viewport
   - Look for the "LLM" tab in the sidebar (press N if sidebar is hidden)

## Configuration

You can customize the addon by modifying environment variables:

- `LLM_API_KEY`: Your API key
- `LLM_API_ENDPOINT`: API endpoint URL (default: OpenAI)
- `LLM_MODEL`: Model to use (default: gpt-4)

## Troubleshooting

### Addon doesn't appear
- Make sure you've enabled it in the Add-ons preferences
- Check the Blender console for error messages

### API errors
- Verify your API key is set correctly
- Check your internet connection
- Ensure you have API credits/quota available

### Code execution errors
- Check the system console for detailed error messages
- Ensure the generated code is valid Python
- Report issues with examples to help improve the system prompt
