# Minecraft Skin Generator Pipeline

A multi-step AI-powered pipeline for generating Minecraft skins from text prompts.

## 🏗️ Architecture Overview

```
Raw Prompt → Step 1 (Normalization) → Step 2 (Style Spec) → Step 3 (Pixel Art) → Minecraft Skin
```

### Pipeline Steps

1. **Step 1: Prompt Gateway** - Normalizes raw text into structured JSON
2. **Step 2: Archetype & Reference Brain** - Generates detailed style specifications
3. **Step 3: Pixel Art Generation** _(Coming Soon)_ - Creates actual Minecraft skin pixels

## 🚀 Quick Start

### Start the Unified Application

```bash
# Install dependencies
source myenv/bin/activate  # or your virtual environment

# Start all services in one application
python main.py
```

**🌐 Access Points:**

- **API Documentation**: http://localhost:8000/docs
- **Full Pipeline**: `POST http://localhost:8000/pipeline`
- **Individual Steps**: `POST http://localhost:8000/step1`, `POST http://localhost:8000/step2`

### Example Usage

#### Full Pipeline

```bash
curl -X POST "http://localhost:8000/pipeline" \
     -H "Content-Type: application/json" \
     -d '{
       "prompt": "samurai warrior with red armor and katana",
       "model_hint": "steve",
       "user_id": "user123"
     }'
```

#### Quick Generate

```bash
curl -X POST "http://localhost:8000/quick-generate" \
     -H "Content-Type: application/json" \
     -d '{
       "prompt": "cute fox with blue jacket"
     }'
```

## 📁 Project Structure

```
minecraft-skin-generator/
├── main.py                    # 🚀 Unified application entry point
├── pipeline/                  # 🔄 Pipeline orchestration
│   ├── orchestrator.py        # Main pipeline logic
│   ├── models.py              # Pipeline data models
│   └── __init__.py
├── steps/                     # 📋 Individual pipeline steps
│   ├── step1_prompt_gateway/  # Step 1: Prompt normalization
│   │   ├── app.py            # FastAPI app (standalone)
│   │   ├── models.py         # Step 1 data models
│   │   └── normalizer.py     # Core normalization logic
│   └── step2_archetype_brain/ # Step 2: Style specification
│       ├── app.py            # FastAPI app (standalone)
│       ├── schemas.py        # Step 2 data models
│       └── llm_client.py     # LLM integration
├── SystemPrompt/              # 🤖 LLM system prompts
│   ├── normalize_user_prompt.txt
│   └── step2_archetype_engine_system.txt
├── shared/                    # 🔧 Shared utilities
│   ├── http_client.py        # HTTP client utilities
│   └── logging_config.py     # Logging configuration
└── README.md
```

## 🔌 API Endpoints

### **Pipeline Endpoints** _(Recommended)_

| Endpoint           | Method | Description               |
| ------------------ | ------ | ------------------------- |
| `/pipeline`        | POST   | Execute complete pipeline |
| `/pipeline/health` | GET    | Pipeline health check     |
| `/quick-generate`  | POST   | Simple prompt → result    |

### **Individual Step Endpoints**

| Endpoint | Method | Description              |
| -------- | ------ | ------------------------ |
| `/step1` | POST   | Normalize prompt only    |
| `/step2` | POST   | Generate style spec only |

### **Utility Endpoints**

| Endpoint  | Method | Description          |
| --------- | ------ | -------------------- |
| `/`       | GET    | API overview         |
| `/health` | GET    | Application health   |
| `/docs`   | GET    | Interactive API docs |

## 💾 Data Flow

### Step 1 Input (Raw Prompt)

```json
{
  "prompt": "samurai warrior with red armor",
  "model_hint": "steve",
  "user_id": "user123"
}
```

### Step 1 Output (Normalized Prompt)

```json
{
  "theme": "samurai warrior",
  "vibe": ["dark", "mystical"],
  "color_intent": {
    "primary": ["red"],
    "secondary": ["black"],
    "accents": ["gold"]
  },
  "materials": ["metal", "cloth"],
  "species": "human",
  "accessories": ["helmet", "scabbard"],
  "face_expression": "angry",
  "cute_scale": 0.2,
  "wow_emphasis": {
    "depth": 0.5,
    "accessories": 0.7,
    "contrast": 0.6
  }
}
```

### Step 2 Output (Style Specification)

```json
{
  "model": "steve",
  "palette": {
    "primary": ["#9E1B1B", "#C42A2A", "#6E1111"],
    "secondary": ["#1A1A1A", "#3A3A3A"],
    "accents": ["#C89F3B", "#E8C55C"]
  },
  "materials": {
    "metal_lacquer": {
      "ramp": ["#3A0F0F", "#9E1B1B", "#C42A2A", "#FFD3C3"],
      "specular_strength": 0.45,
      "grain": "metallic"
    }
  },
  "face": {
    "eyes": "narrow",
    "brows": "angry",
    "mouth": "flat"
  },
  "accessories": ["helmet_crest", "pauldrons_heavy"],
  "wow_knobs": {
    "contrast_boost": 0.2,
    "saturation_boost": 0.1,
    "overlay_complexity": 0.7
  }
}
```

## 🔧 Configuration

### Environment Variables

- `OPENAI_API_KEY` - For real LLM integration (optional, uses mock by default)
- `LOG_LEVEL` - Logging level (DEBUG, INFO, WARNING, ERROR)

### Pipeline Configuration

The pipeline supports various configuration options:

- Service URLs and timeouts
- Retry settings
- Feature toggles for individual steps

## 🧪 Development

### Running Individual Steps (For Development)

```bash
# Step 1 only (port 8001)
uvicorn steps.step1_prompt_gateway.app:app --port 8001 --reload

# Step 2 only (port 8002)
uvicorn steps.step2_archetype_brain.main:app --port 8002 --reload
```

### Testing

```bash
# Test Step 1
python -c "
from steps.step1_prompt_gateway.normalizer import normalize_prompt
import asyncio

async def test():
    result = await normalize_prompt('cute fox with blue jacket')
    print(result)

asyncio.run(test())
"

# Test Step 2
python -c "
from steps.step2_archetype_brain.llm_client import generate_style_spec
from steps.step2_archetype_brain.schemas import NormalizedPrompt
import asyncio

async def test():
    prompt = NormalizedPrompt(theme='samurai', raw_prompt='test')
    result = await generate_style_spec(prompt)
    print(result.dict())

asyncio.run(test())
"
```

## 🎯 Supported Archetypes

- **Samurai**: Traditional Japanese motifs, layered armor, katana accessories
- **Cyberpunk**: Neon accents, tech accessories, angular designs
- **Pirate**: Nautical accessories, weathered materials, bandanas
- **Animal**: Fur textures, ear accessories, tail, paw details
- **Knight**: Heavy armor, heraldic symbols, shields
- **Wizard**: Robes, magical accessories, staffs, pointed hats

## 🔮 Future Steps

- **Step 3**: Pixel Art Generation - Convert style specs to actual Minecraft skin pixels
- **Step 4**: Quality Enhancement - Post-processing and refinement
- **Step 5**: Format Export - Multiple output formats (PNG, skin files, etc.)

## 🤝 Contributing

The modular architecture makes it easy to:

- Add new pipeline steps
- Enhance existing steps
- Integrate different LLM providers
- Add new archetype support

Each step is independently testable and can run as a standalone service or as part of the unified pipeline.

## 📊 Monitoring

- Health checks at `/health` and `/pipeline/health`
- Comprehensive logging throughout the pipeline
- Processing time tracking and error rate monitoring
- Individual step status monitoring

---

**🎮 Ready to generate some amazing Minecraft skins!** Start with the unified application and use the interactive docs at `/docs` to explore all available endpoints.
