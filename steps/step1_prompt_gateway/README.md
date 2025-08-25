# 🛡️ Prompt Gateway & Safety Module

The Prompt Gateway is the first stage of the Minecraft Skin Generator pipeline. It serves as a safety filter and prompt normalizer that converts raw user input into structured JSON suitable for downstream processing.

## 🎯 Purpose

- **Safety Filtering**: Block inappropriate, harmful, or copyright-infringing content
- **Prompt Normalization**: Convert vague user requests into structured, detailed specifications
- **Schema Validation**: Ensure output conforms to the expected JSON schema
- **Fallback Handling**: Graceful degradation when LLM services are unavailable

## 🏗️ Architecture

```
Raw User Input → Safety Check → LLM Normalization → Schema Validation → Structured Output
                      ↓                ↓                   ↓
                   Blocklist       mlvoca.com API      Pydantic Models
                   Filtering      (DeepSeek R1)        + Transform Layer
                      ↓                ↓
                  Block/Allow      Fallback Parser
```

## 🔧 Components

### 1. Safety Filters (`check_blocklists`)

- **Brand Protection**: Blocks copyrighted characters (Mario, Darth Vader, etc.)
- **Content Safety**: Filters sexual, hateful, or inappropriate content
- **Profanity Filter**: Basic profanity detection
- **Regex-based**: Fast, deterministic filtering

### 2. LLM Normalizer (`call_normalizer_llm`)

- **Free LLM API**: Uses mlvoca.com's free DeepSeek R1 model
- **System Prompt**: Detailed instructions for JSON output format
- **Error Handling**: Robust handling of API failures and malformed responses
- **Data Transformation**: Converts various LLM output formats to consistent schema

### 3. Fallback Parser (`fallback_normalizer`)

- **Rule-based Logic**: Simple heuristics for common patterns
- **Reliability**: Ensures service availability when LLM is down
- **Pattern Matching**: Keyword-based theme and attribute detection

### 4. Schema Validation

- **Pydantic Models**: Type-safe validation of output
- **Transform Layer**: Handles inconsistent LLM responses
- **Default Values**: Sensible fallbacks for missing data

## 📋 API Specification

### Input Schema (`RawPrompt`)

```json
{
  "prompt": "string", // Required: User's raw prompt
  "model_hint": "string", // Optional: "steve" or "alex"
  "user_id": "string" // Optional: User identifier
}
```

### Output Schema (`NormalizedPrompt`)

```json
{
  "theme": "string", // Broad character archetype
  "vibe": ["string"], // Emotional tones
  "color_intent": {
    "primary": ["string"], // Main colors
    "secondary": ["string"], // Supporting colors
    "accents": ["string"] // Highlight colors
  },
  "materials": ["string"], // Textures and fabrics
  "species": "string", // Character type
  "base_layer": ["string"], // Core clothing/armor
  "overlay_layer": ["string"], // Additional layers
  "accessories": ["string"], // Extra items
  "face_expression": "string", // Facial mood
  "cute_scale": 0.5, // 0.0-1.0 cute vs serious
  "wow_emphasis": {
    "depth": 0.5, // 3D layering emphasis
    "accessories": 0.5, // Detail emphasis
    "contrast": 0.5 // Visual contrast
  },
  "symbol": {
    // Optional emblem
    "location": "string",
    "style": "string",
    "size": "string"
  },
  "model_hint": "steve", // Minecraft model type
  "seed_hint": 123456789, // Deterministic seed
  "raw_prompt": "string" // Original input
}
```

## 🚀 Usage Examples

### Basic Usage

```bash
curl -X POST "http://localhost:8000/prompt/normalize" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "cute fox with blue jacket and katana",
    "model_hint": "steve"
  }'
```

### Response Example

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

## ⚙️ Configuration

### Environment Variables

```bash
# No configuration required - uses free mlvoca.com API
# Optional: Adjust logging level
export LOG_LEVEL=INFO
```

### System Prompt Customization

Edit `SystemPrompt/normalize_user_prompt.txt` to customize LLM behavior:

- Modify output schema requirements
- Add new safety rules
- Adjust normalization instructions

### Blocklist Configuration

Update regex patterns in `app.py`:

```python
BRAND_BLOCKLIST = [r"\b(darth vader|mario|...)\b"]
SEXUAL_REGEX = [r"(?i)\b(nude|naked|...)\b"]
HATE_REGEX = [r"(?i)\b(inappropriate_terms)\b"]
PROFANITY_REGEX = [r"(?i)\b(profanity_terms)\b"]
```

## 🧪 Testing

### Manual Testing

```bash
# Test valid prompt
curl -X POST "http://localhost:8000/prompt/normalize" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "samurai warrior with red armor"}'

# Test blocked content
curl -X POST "http://localhost:8000/prompt/normalize" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "naked character"}'
```

### Automated Testing

```bash
# Run test suite
python test_api.py

# Test with specific patterns
python -m pytest tests/ -v
```

## 🛠️ Development

### Adding New Safety Rules

1. Add regex pattern to appropriate blocklist
2. Test with sample inputs
3. Update documentation

### Customizing LLM Prompts

1. Edit `SystemPrompt/normalize_user_prompt.txt`
2. Test with various input types
3. Validate output schema compliance

### Extending Schema

1. Update Pydantic models in `app.py`
2. Modify system prompt schema section
3. Update transform layer validation
4. Test backwards compatibility

## 📊 Performance & Reliability

### Response Times

- **LLM Mode**: 3-15 seconds (depending on mlvoca.com load)
- **Fallback Mode**: <100ms (rule-based parsing)

### Availability

- **Free API**: No rate limits, but may be slower during peak usage
- **Fallback**: 100% uptime with degraded functionality
- **Monitoring**: Built-in error logging and fallback triggers

### Error Handling

- Invalid JSON from LLM → Fallback parser
- API timeout → Fallback parser
- Network issues → Fallback parser
- Validation errors → Default values + logging

## 🔄 Integration

This module outputs structured JSON that feeds into the next pipeline stage:

- **Input**: Raw user prompts
- **Output**: Normalized JSON for Archetype & Reference Brain module
- **Interface**: RESTful API with standard HTTP status codes
- **Format**: JSON with strict schema validation

## 📈 Future Enhancements

1. **Advanced Safety**: ML-based content classification
2. **Multi-language**: Support for non-English prompts
3. **Caching**: Redis cache for common prompt patterns
4. **Analytics**: User prompt analysis and optimization
5. **A/B Testing**: Multiple normalization strategies
