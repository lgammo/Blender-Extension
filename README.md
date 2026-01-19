# Blender LLM Assistant

An AI-powered Blender addon that uses Large Language Models to generate and execute Blender Python code from natural language prompts.

## Features

- 🤖 Natural language interface for Blender operations
- 🔧 Automatic code generation using LLM
- ⚡ Direct execution in Blender
- 🎨 Integrated UI in Blender's 3D viewport
- 🔌 Support for multiple LLM providers

## Quick Start

1. Install the addon (see [Setup Guide](docs/setup.md))
2. Set your API key
3. Open Blender and find the LLM tab in the sidebar
4. Type your command (e.g., "Create a blue cube at the origin")
5. Click Execute

## Examples

```
"Create a red sphere at position (2, 0, 0)"
"Add a subdivide modifier to the selected object"
"Create a camera looking at the origin"
"Delete all cubes in the scene"
"Create a simple material with emission"
```

## Architecture

```
blender-llm-addon/
├── addon/          # Main addon code
├── prompts/        # System prompts for LLM
└── docs/           # Documentation
```

## Development

See [Setup Guide](docs/setup.md) for installation and configuration.

See [Roadmap](docs/roadmap.md) for planned features.

## Requirements

- Blender 3.0+
- Python 3.9+
- LLM API key (OpenAI, Anthropic, etc.)

## License

MIT License - See LICENSE file for details

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Disclaimer

This addon executes AI-generated code in Blender. Always review generated code before execution in production environments. Use at your own risk.

## Support

For issues and questions, please open an issue on GitHub.
