# Step 2: Archetype & Reference Brain

This is the second step in the Minecraft Skin Generator pipeline. It transforms normalized prompts from Step 1 into detailed **StyleSpec** JSON specifications that define all the visual elements needed for skin generation.

## Overview

The Archetype & Reference Brain takes structured prompt data and enhances it with:

- **🎨 Color Palettes**: Generates hex color schemes with primary, secondary, and accent colors
- **🧱 Material Specifications**: Creates material ramps with shadow/highlight gradients
- **⚔️ Archetype Enhancement**: Adds archetype-specific accessories, symbols, and details
- **😊 Face Expression Mapping**: Translates expressions into specific facial features
- **✨ Visual Enhancement**: Applies "wow factors" for visual impact and contrast

## Input/Output

### Input: `NormalizedPrompt` (from Step 1)

```json
{
  "theme": "samurai warrior",
  "vibe": ["dark", "mystical"],
  "color_intent": {
    "primary": ["red"],
    "secondary": ["black"],
    "accents": ["gold"]
  },
  "materials": ["metal", "cloth", "leather"],
  "species": "human",
  "accessories": ["helmet", "scabbard"],
  "face_expression": "angry",
  "cute_scale": 0.2,
  "wow_emphasis": {
    "depth": 0.5,
    "accessories": 0.7,
    "contrast": 0.6
  },
  "seed_hint": 421337842
}
```

### Output: `StyleSpec` (for Step 3)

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
    },
    "cloth_dark": {
      "ramp": ["#121212", "#1A1A1A", "#2A2A2A", "#3A3A3A"],
      "grain": "weave_fine"
    }
  },
  "face": {
    "eyes": "narrow",
    "brows": "angry",
    "mouth": "flat",
    "extras": []
  },
  "accessories": ["helmet_crest", "pauldrons_heavy", "scabbard_left"],
  "symbol": {
    "chest_center": {
      "type": "mon",
      "palette": "accents",
      "size": "small"
    }
  },
  "wow_knobs": {
    "contrast_boost": 0.2,
    "saturation_boost": 0.1,
    "overlay_complexity": 0.7,
    "face_expressiveness": 0.6
  },
  "seed": 421337842
}
```

## API Endpoints

### `POST /step2`

Main pipeline endpoint that returns `Step2Output` with metadata.

### `POST /stylespec`

Direct endpoint that returns just the `StyleSpec` data.

### `GET /health`

Health check endpoint.

## Architecture

### Core Components

1. **`schemas.py`** - Pydantic models for data validation
2. **`llm_client.py`** - LLM integration with fallback generation
3. **`main.py`** - FastAPI application and routes
4. **`system_prompts/`** - LLM system prompt definitions

### Supported Archetypes

- **Samurai**: Traditional Japanese motifs, layered armor, katana accessories
- **Cyberpunk**: Neon accents, tech accessories, angular designs
- **Pirate**: Nautical accessories, weathered materials, bandanas/hats
- **Animal (Fox/Wolf/Cat)**: Fur textures, ear accessories, tail, paw details
- **Knight**: Heavy armor, heraldic symbols, shields
- **Wizard**: Robes, magical accessories, staffs, pointed hats

## Running the Service

### Start the Server

```bash
cd step2_archetype_brain
uvicorn main:app --host 0.0.0.0 --port 8002 --reload
```

### API Documentation

Visit http://localhost:8002/docs for interactive Swagger UI.

### Example Usage

```bash
curl -X POST "http://localhost:8002/step2" \
     -H "Content-Type: application/json" \
     -d '{
       "theme": "samurai warrior",
       "vibe": ["dark", "mystical"],
       "color_intent": {"primary": ["red"], "secondary": ["black"], "accents": ["gold"]},
       "materials": ["metal", "cloth"],
       "species": "human",
       "accessories": ["helmet", "scabbard"],
       "face_expression": "angry",
       "cute_scale": 0.2,
       "raw_prompt": "samurai warrior in red armor"
     }'
```

## LLM Integration

The service includes both real LLM integration (OpenAI) and a sophisticated mock client for testing:

- **Mock Client**: Generates deterministic, archetype-aware responses
- **OpenAI Client**: Ready for production use (requires API key)
- **Fallback**: Automatic fallback to mock if LLM fails

## Development

### Testing

```bash
# Test the mock generation
python -c "
from step2_archetype_brain.llm_client import MockLLMClient
from step2_archetype_brain.schemas import NormalizedPrompt
import asyncio

async def test():
    client = MockLLMClient()
    prompt = NormalizedPrompt(
        theme='samurai warrior',
        raw_prompt='test'
    )
    result = await client.generate_style_spec(prompt)
    print(result)

asyncio.run(test())
"
```

### Configuration

- Set `OPENAI_API_KEY` environment variable to use real OpenAI
- Set `USE_OPENAI=true` to enable OpenAI client (when implemented)
- Default uses mock client for reliable testing

## Next Steps

This StyleSpec output is designed to be consumed by Step 3 (Pixel Art Generation), which will use the color palettes, material specifications, and design details to generate the actual Minecraft skin pixels.
