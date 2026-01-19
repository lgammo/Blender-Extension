<div align="center">

# Blender LLM Assistant

  <img src="demo/image2.png" alt="Blender LLM Assistant Banner" width="100%"/>
  
  <h3>Talk to Blender. Watch it create.</h3>
  <p>AI-powered Python code generation for Blender artists and developers.</p>

[![Blender](https://img.shields.io/badge/Blender-3.0%2B-orange?logo=blender)](https://www.blender.org/)
[![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

[Installation](#installation) • [Quick Start](#quick-start) • [Examples](#examples) • [Troubleshooting](#troubleshooting)

</div>

---

## Demo Video

https://github.com/suryansh00001/Blender-Extension/raw/main/demo/video.mp4

*Watch the addon in action - from prompt to execution*

---

## Screenshot

<div align="center">
  <img src="demo/image.png" alt="Blender LLM Assistant Interface" width="800"/>
  <p><em>Natural language interface directly in Blender's 3D Viewport</em></p>
</div>

---

## What is this?

Type what you want in plain English → AI generates Python code → Blender executes it instantly.

**Examples:**
- "Create a blue sphere at (0, 0, 2)" → Blue sphere appears
- "Add subdivision modifier with 3 levels" → Modifier applied
- "Delete all cubes" → Scene cleaned

No coding required. No documentation needed. Just describe what you want.

---

## Features

**Multi-AI Support**  
OpenAI GPT-4 • Anthropic Claude • Google Gemini • Custom APIs

**Safe & Secure**  
- Code validation before execution
- Blocks file system access
- Blocks network operations  
- Preview mode available

**Built for Blender**  
- Native UI integration
- Works in 3D Viewport sidebar
- One-click execution
- API keys stored securely

---

## Installation

**1. Get an API Key**

Choose one provider (Gemini has a free tier):
- [Google Gemini](https://makersuite.google.com/app/apikey) - **FREE tier**
- [OpenAI](https://platform.openai.com/api-keys) - Most powerful
- [Anthropic](https://console.anthropic.com/) - Claude models

**2. Download & Install**

```bash
# Download
git clone https://github.com/suryansh00001/Blender-Extension.git
```

Or download `blender_llm_addon.zip` from releases.

**3. Install in Blender**

1. Open Blender
2. Edit → Preferences → Add-ons
3. Click "Install..." → Select `blender_llm_addon.zip`
4. Enable "Blender LLM Assistant"
5. Expand addon → Paste your API key
6. Done!

---

## Quick Start

**Step 1:** Press `N` in 3D Viewport  
**Step 2:** Find "LLM" tab  
**Step 3:** Select your AI provider  
**Step 4:** Type: "Create a red cube"  
**Step 5:** Click "Generate & Execute"  
**Step 6:** ✨ Magic!

---

## Examples

| What You Type | What Happens |
|---------------|--------------|
| "Create a blue sphere" | Blue sphere at origin |
| "Delete all cubes" | Removes all cube objects |
| "Add camera at (10, -10, 5)" | Camera looking at origin |
| "Subdivide selected 3 times" | Adds subdivision modifier |
| "Make it metallic gold" | Applies gold material |
| "Create 8 spheres in a circle" | Circular array of spheres |

**More Examples:**
- "Animate selected rotating 360 degrees over 120 frames"
- "Create a procedural tree with 5 branches"
- "Apply glass material with roughness 0.1"
- "Organize all cubes into a collection"
- "Set up 3-point lighting"

---

## Troubleshooting

### "API key not configured"
→ Edit → Preferences → Add-ons → Expand addon → Enter API key

### "requests module not found"  
→ Install in Blender's Python:
```bash
"C:\Program Files\Blender Foundation\Blender 4.4\4.4\python\bin\python.exe" -m pip install requests
```

### Panel not showing
→ Press `N` in 3D Viewport (not other editors)

### Code not executing
→ Enable preview mode → Check console for errors

### Still broken?
→ Click "Test Configuration" → Check console output → [Open issue](https://github.com/suryansh00001/Blender-Extension/issues)

**More help:** [TEST_GUIDE.md](TEST_GUIDE.md) • [Discussions](https://github.com/suryansh00001/Blender-Extension/discussions)

---

## Security

This addon is safe by design:

**Blocked:** File access • Network requests • System commands • Dangerous imports  
**Allowed:** Blender operations • Object creation • Materials • Animation

All code is validated before execution. Use preview mode for additional safety.

Full details: [SECURITY.md](SECURITY.md)

---

## Documentation

### API Provider Comparison

| Provider | Speed | Cost | Best For |
|----------|-------|------|----------|
| **Gemini Flash** | ⚡ Fastest | **FREE** | Quick tasks, testing |
| **Gemini Pro** | Fast | **FREE** | Complex operations |
| **GPT-4** | Medium | $$$ | Most reliable |
| **Claude** | Medium | $$ | Creative tasks |

### Configuration

**API Keys:** Store in Blender preferences or environment variables  
**Preview Mode:** Review code before execution  
**Models:** Configurable in `addon/config.py`

**Environment Variables (optional):**
```bash
export OPENAI_API_KEY="sk-your-key"
export GEMINI_API_KEY="your-key"
export ANTHROPIC_API_KEY="sk-ant-your-key"
```

### Project Structure

```
addon/
├── __init__.py          # Registration & preferences
├── operators.py         # User actions
├── panels.py            # UI interface
├── llm_client.py        # API communication
├── executor.py          # Safe code execution
├── config.py            # Settings management
└── prompts/             # AI instructions
```

**Requirements:** Blender 3.0+ • Python 3.9+ • Internet connection

---

## Contributing

Found a bug? Have an idea? Contributions welcome!

1. Fork the repo
2. Create a branch: `git checkout -b feature-name`
3. Make changes and test in Blender
4. Commit: `git commit -m 'Add feature'`
5. Push: `git push origin feature-name`
6. Open a pull request

See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guidelines.

---

## Roadmap

**v1.1** - Local LLM support (Ollama), Code history, Batch operations  
**v1.2** - Multi-step workflows, Template library, Voice input  
**v2.0** - **Full conversational chatbot interface** with context memory and interactive dialogue  
**Future** - Community prompt library, Video tutorials, Blender 4.5+ features

### Vision: Conversational AI Assistant

Future versions will transform this into a proper chatbot experience where you can have back-and-forth conversations with the AI, refine results iteratively, and build complex scenes through natural dialogue. The AI will remember context, suggest improvements, and guide you through multi-step creative processes.

Full roadmap: [docs/roadmap.md](docs/roadmap.md)

---

## Changelog

**v1.0.0 (2026-01-20)** - Initial release  
- Multi-provider LLM support (OpenAI, Anthropic, Gemini, Custom)
- Natural language to Python code generation
- Code preview mode
- Security validation system
- API key management in preferences

Full history: [CHANGELOG.md](CHANGELOG.md)

---

## License

MIT License - Free to use, modify, distribute.

```
Copyright (c) 2026 Suryansh
```

See [LICENSE](LICENSE) for full text.

---

## About

**Author & Creator:** [Suryansh](https://github.com/suryansh00001)

A developer passionate about AI, 3D graphics, and making powerful tools accessible to everyone. This project was built from scratch to bridge the gap between natural language and Blender's Python API.

**Connect:**
- GitHub: [@suryansh00001](https://github.com/suryansh00001)
- Repository: [Blender-Extension](https://github.com/suryansh00001/Blender-Extension)

**Special Thanks:** Blender Foundation • OpenAI • Anthropic • Google • All contributors

---

## Links

[Report Bug](https://github.com/suryansh00001/Blender-Extension/issues) • [Request Feature](https://github.com/suryansh00001/Blender-Extension/issues) • [Discussions](https://github.com/suryansh00001/Blender-Extension/discussions) • [Wiki](https://github.com/suryansh00001/Blender-Extension/wiki)

---

**⭐ Star this repo if you find it useful!**

*Made with ❤️ by Suryansh for the Blender community*

© 2026 Suryansh. Licensed under MIT.
