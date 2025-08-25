# � Minecraft Skin Generator

An AI-powered pipeline for generating custom Minecraft skins from natural language descriptions. Transform simple prompts like "cute fox with blue jacket" into detailed, pixel-perfect Minecraft skins.

## 🌟 Features

- **Natural Language Input**: Describe your character in plain English
- **AI-Powered Processing**: Multiple AI stages for intelligent skin generation
- **Safety Filtering**: Built-in content moderation and copyright protection
- **Free & Open Source**: Uses free AI APIs with no usage limits
- **High Quality Output**: Generates detailed, Minecraft-compatible skins
- **Extensible Pipeline**: Modular architecture for easy customization

## 🏗️ Architecture Overview

The system uses a multi-stage AI pipeline to transform user prompts into Minecraft skins:

```
Raw Prompt → [1] Prompt Gateway → [2] Archetype Brain → [3] Reference Brain → [4] Skin Generator → Final Skin
              ↓                    ↓                   ↓                    ↓
           Safety Filter        Theme Analysis      Visual References    Pixel Generation
           Normalization       Style Mapping       Color Palettes       Detail Rendering
```

### Pipeline Stages

| Stage                   | Status          | Description                               | Technology         |
| ----------------------- | --------------- | ----------------------------------------- | ------------------ |
| **[1] Prompt Gateway**  | ✅ **Complete** | Safety filtering and prompt normalization | FastAPI + Free LLM |
| **[2] Archetype Brain** | 🔄 Planning     | Character theme and style analysis        | TBD                |
| **[3] Reference Brain** | 🔄 Planning     | Visual reference and palette generation   | TBD                |
| **[4] Skin Generator**  | 🔄 Planning     | Final pixel-level skin generation         | TBD                |

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Git

### Installation

```bash
# Clone the repository
git clone https://github.com/your-username/minecraft-skin-generator.git
cd minecraft-skin-generator

# Create virtual environment
python3 -m venv myenv
source myenv/bin/activate  # On Windows: myenv\Scripts\activate

# Install dependencies
pip install fastapi uvicorn pydantic httpx
```

### Running the Prompt Gateway

```bash
# Start the server
uvicorn prompt_gateway.app:app --reload --host 0.0.0.0 --port 8000

# The API will be available at:
# - API: http://localhost:8000
# - Documentation: http://localhost:8000/docs
```

### Test the API

```bash
# Test with a simple prompt
curl -X POST "http://localhost:8000/prompt/normalize" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "cute fox with blue jacket and katana",
    "model_hint": "steve"
  }'
```

## 📋 Current Status: Stage 1 Complete

### ✅ Prompt Gateway & Safety Module

The first stage is fully implemented and operational:

- **Safety Filtering**: Blocks inappropriate content and copyrighted characters
- **AI Normalization**: Uses free LLM API (mlvoca.com) to structure prompts
- **Schema Validation**: Converts raw text to structured JSON
- **Fallback System**: Rule-based parsing when AI is unavailable
- **RESTful API**: FastAPI with automatic documentation

**Example transformation:**

```
Input:  "cute fox with blue jacket"
Output: Structured JSON with theme, colors, materials, accessories, etc.
```

See [`prompt_gateway/README.md`](prompt_gateway/README.md) for detailed documentation.

## 🔧 Module Documentation

### Stage 1: Prompt Gateway

- **Location**: [`prompt_gateway/`](prompt_gateway/)
- **Documentation**: [`prompt_gateway/README.md`](prompt_gateway/README.md)
- **API Docs**: http://localhost:8000/docs (when running)
- **Status**: ✅ Production Ready

### Upcoming Stages

- **Stage 2**: Archetype & Reference Brain (Planning)
- **Stage 3**: Visual Reference Generation (Planning)
- **Stage 4**: Skin Pixel Generation (Planning)

## 🛠️ Development

### Project Structure

```
minecraft-skin-generator/
├── prompt_gateway/           # Stage 1: Prompt normalization
│   ├── app.py               # FastAPI application
│   └── README.md            # Detailed documentation
├── SystemPrompt/            # AI prompts and instructions
│   └── normalize_user_prompt.txt
├── Schema/                  # JSON schemas
│   └── normalizedPromptSchema.json
├── tests/                   # Test suites
│   └── test_gateway.py
└── README.md               # This file
```

### Running Tests

```bash
# Test the Prompt Gateway
python tests/test_gateway.py

# Manual API testing
python test_api.py
```

### Adding New Stages

Each pipeline stage should:

1. Have its own directory with dedicated README
2. Follow the established JSON schema interfaces
3. Include comprehensive tests
4. Provide fallback mechanisms for reliability

## 🌐 API Reference

### Prompt Gateway API

**Endpoint**: `POST /prompt/normalize`

**Input**:

```json
{
  "prompt": "cute fox with blue jacket and katana",
  "model_hint": "steve",
  "user_id": "optional"
}
```

**Output**:

```json
{
  "theme": "cute fox",
  "vibe": ["intense"],
  "color_intent": {
    "primary": ["blue"],
    "secondary": [],
    "accents": []
  },
  "materials": ["plating", "tunic"],
  "species": "fox",
  "base_layer": ["kimono"],
  "overlay_layer": ["coat"],
  "accessories": ["belt"],
  "face_expression": "smiling",
  "cute_scale": 0.5,
  "wow_emphasis": {
    "depth": 1.0,
    "accessories": 1.0,
    "contrast": 1.0
  },
  "symbol": null,
  "model_hint": "steve",
  "seed_hint": 499906936,
  "raw_prompt": "cute fox with blue jacket and katana"
}
```

## 🔒 Safety & Content Policy

- **Copyright Protection**: Blocks famous characters and brands
- **Content Filtering**: Removes inappropriate or harmful requests
- **Age Appropriate**: Suitable for all ages
- **Configurable**: Easy to add new safety rules

## 🤝 Contributing

We welcome contributions! Here's how to help:

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** your changes (`git commit -m 'Add amazing feature'`)
4. **Push** to the branch (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request

### Contribution Areas

- 🧠 **AI Pipeline Stages**: Implement stages 2-4
- 🎨 **UI/Frontend**: Web interface for the generator
- 🧪 **Testing**: Comprehensive test coverage
- 📚 **Documentation**: Improve guides and examples
- 🔧 **Performance**: Optimization and caching

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **mlvoca.com** for providing free LLM API access
- **FastAPI** for the excellent web framework
- **Pydantic** for robust data validation
- **Minecraft** community for inspiration

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/your-username/minecraft-skin-generator/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-username/minecraft-skin-generator/discussions)
- **Documentation**: Module-specific README files

---

**Status**: Stage 1 Complete ✅ | Stages 2-4 In Planning 🔄
