# step2_archetype_brain/llm_client.py
"""
LLM Client for Step 2: Archetype & Reference Brain

This module handles communication with LLM services for generating style specifications.
Includes both real LLM integration and fallback generation.
"""

import json
import logging
import time
from typing import Dict, Any, Optional
import os
from pathlib import Path

# For now, we'll create a mock client that can be easily replaced with real OpenAI
# import openai  # Uncomment when ready to use real OpenAI

from .schemas import NormalizedPrompt, StyleSpec

logger = logging.getLogger("step2-llm-client")


def load_system_prompt() -> str:
    """Load the system prompt from the markdown file."""
    try:
        # Use relative path from project root
        import os
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        prompt_path = os.path.join(project_root, "SystemPrompt", "step2_archetype_brain_system.md")
        with open(prompt_path, "r") as f:
            return f.read().strip()
    except Exception as e:
        logger.error(f"Failed to load system prompt: {e}")
        return "You are a helpful assistant that generates style specifications for Minecraft skins."


class MockLLMClient:
    """
    Mock LLM client that generates deterministic responses for testing.
    Replace this with real OpenAI client when ready.
    """
    
    def __init__(self):
        self.model = "mock-gpt-4"
    
    async def generate_style_spec(self, normalized_prompt: NormalizedPrompt) -> Dict[str, Any]:
        """
        Generate a style spec using mock logic.
        This provides a fallback that generates reasonable responses.
        """
        logger.info(f"Generating mock style spec for theme: {normalized_prompt.theme}")
        
        # Simulate processing time
        await self._simulate_delay()
        
        # Generate based on theme and other attributes
        spec = self._generate_mock_spec(normalized_prompt)
        
        return spec
    
    async def _simulate_delay(self):
        """Simulate LLM processing delay."""
        import asyncio
        await asyncio.sleep(0.5)  # 500ms delay
    
    def _generate_mock_spec(self, prompt: NormalizedPrompt) -> Dict[str, Any]:
        """Generate a mock style specification based on the input."""
        
        # Determine archetype
        theme_lower = prompt.theme.lower()
        archetype = "generic"
        
        if any(word in theme_lower for word in ["samurai", "japanese", "warrior", "katana"]):
            archetype = "samurai"
        elif any(word in theme_lower for word in ["cyber", "tech", "neon", "robot"]):
            archetype = "cyberpunk"
        elif any(word in theme_lower for word in ["pirate", "sea", "ship", "captain"]):
            archetype = "pirate"
        elif any(word in theme_lower for word in ["fox", "wolf", "cat", "animal"]):
            archetype = "animal"
        elif any(word in theme_lower for word in ["knight", "armor", "medieval"]):
            archetype = "knight"
        elif any(word in theme_lower for word in ["wizard", "mage", "magic"]):
            archetype = "wizard"
        
        # Generate palette based on color intent
        palette = self._generate_palette(prompt.color_intent, archetype)
        
        # Generate materials
        materials = self._generate_materials(prompt.materials, archetype, palette)
        
        # Generate face
        face = self._generate_face(prompt.face_expression, prompt.cute_scale)
        
        # Generate accessories
        accessories = self._generate_accessories(prompt.accessories, archetype)
        
        # Generate symbol
        symbol = self._generate_symbol(prompt.symbol, archetype)
        
        # Generate wow knobs
        wow_knobs = self._generate_wow_knobs(prompt.wow_emphasis)
        
        return {
            "model": prompt.model_hint or "steve",
            "palette": palette,
            "materials": materials,
            "face": face,
            "accessories": accessories,
            "symbol": symbol,
            "wow_knobs": wow_knobs,
            "seed": prompt.seed_hint or 12345
        }
    
    def _generate_palette(self, color_intent, archetype: str) -> Dict[str, list]:
        """Generate color palette based on color intent and archetype."""
        
        # Default palettes by archetype
        archetype_palettes = {
            "samurai": {
                "primary": ["#8B0000", "#DC143C", "#B22222"],
                "secondary": ["#1C1C1C", "#2F2F2F"],
                "accents": ["#FFD700", "#FFA500"]
            },
            "cyberpunk": {
                "primary": ["#0A0A0A", "#1A1A2E", "#16213E"],
                "secondary": ["#0F3460", "#0E6BA8"],
                "accents": ["#00FF41", "#FF073A"]
            },
            "pirate": {
                "primary": ["#654321", "#8B4513", "#A0522D"],
                "secondary": ["#2F1B14", "#1A0F0A"],
                "accents": ["#FFD700", "#C0C0C0"]
            },
            "animal": {
                "primary": ["#FF6B35", "#FF8E53", "#FFAD73"],
                "secondary": ["#FFFFFF", "#F0F0F0"],
                "accents": ["#4ECDC4", "#45B7D1"]
            },
            "knight": {
                "primary": ["#2C3E50", "#34495E", "#5D6D7E"],
                "secondary": ["#1B2631", "#17202A"],
                "accents": ["#F1C40F", "#E74C3C"]
            },
            "wizard": {
                "primary": ["#4A148C", "#6A1B9A", "#8E24AA"],
                "secondary": ["#1A237E", "#283593"],
                "accents": ["#00BCD4", "#FFC107"]
            },
            "generic": {
                "primary": ["#3E2723", "#5D4037", "#795548"],
                "secondary": ["#212121", "#424242"],
                "accents": ["#FF5722", "#FFC107"]
            }
        }
        
        base_palette = archetype_palettes.get(archetype, archetype_palettes["generic"])
        
        # If color intent is provided, try to incorporate it
        if color_intent.primary or color_intent.secondary or color_intent.accents:
            # For now, use base palette but this could be enhanced to map color names to hex
            pass
        
        return base_palette
    
    def _generate_materials(self, materials_list: list, archetype: str, palette: dict) -> Dict[str, dict]:
        """Generate material specifications."""
        
        material_specs = {}
        
        # Common materials mapping
        material_mappings = {
            "metal": {
                "ramp": ["#2C2C2C", "#4A4A4A", "#6A6A6A", "#CCCCCC"],
                "specular_strength": 0.8,
                "grain": "metallic"
            },
            "cloth": {
                "ramp": ["#1A1A1A", "#2A2A2A", "#3A3A3A", "#4A4A4A"],
                "specular_strength": 0.1,
                "grain": "weave_fine"
            },
            "leather": {
                "ramp": ["#3B2F1F", "#5D4E37", "#8B7355", "#D2B48C"],
                "specular_strength": 0.3,
                "grain": "crackle"
            },
            "wood": {
                "ramp": ["#4A3C28", "#8B7355", "#DEB887", "#F5DEB3"],
                "specular_strength": 0.2,
                "grain": "rough"
            }
        }
        
        # Add materials from the list
        for material in materials_list:
            material_key = material.lower().replace(" ", "_")
            if material.lower() in material_mappings:
                material_specs[material_key] = material_mappings[material.lower()]
            else:
                # Generic material
                material_specs[material_key] = {
                    "ramp": ["#2A2A2A", "#4A4A4A", "#6A6A6A", "#8A8A8A"],
                    "specular_strength": 0.3,
                    "grain": "smooth"
                }
        
        # Ensure we have at least one material
        if not material_specs:
            material_specs["base_skin"] = {
                "ramp": ["#C68642", "#DDBF94", "#F0D5A8", "#FAEBD7"],
                "specular_strength": 0.1,
                "grain": "smooth"
            }
        
        return material_specs
    
    def _generate_face(self, expression: Optional[str], cute_scale: float) -> Dict[str, Any]:
        """Generate facial specification."""
        
        if not expression:
            # Default based on cute scale
            if cute_scale > 0.7:
                return {"eyes": "large", "brows": "raised", "mouth": "smile", "extras": []}
            else:
                return {"eyes": "normal", "brows": "neutral", "mouth": "neutral", "extras": []}
        
        expression_mappings = {
            "happy": {"eyes": "upturned", "brows": "raised", "mouth": "smile", "extras": []},
            "angry": {"eyes": "narrow", "brows": "furrowed", "mouth": "frown", "extras": []},
            "serious": {"eyes": "focused", "brows": "neutral", "mouth": "flat", "extras": []},
            "cute": {"eyes": "large", "brows": "raised", "mouth": "small_smile", "extras": ["blush"]},
            "sad": {"eyes": "droopy", "brows": "lowered", "mouth": "frown", "extras": []},
            "surprised": {"eyes": "wide", "brows": "raised", "mouth": "open", "extras": []}
        }
        
        return expression_mappings.get(expression.lower(), {
            "eyes": "normal", "brows": "neutral", "mouth": "neutral", "extras": []
        })
    
    def _generate_accessories(self, accessories_list: list, archetype: str) -> list:
        """Generate accessories based on input and archetype."""
        
        # Archetype-specific accessories
        archetype_accessories = {
            "samurai": ["helmet_crest", "shoulder_guards", "chest_plate", "arm_guards", "leg_guards"],
            "cyberpunk": ["visor", "tech_implants", "glowing_strips", "armor_plating"],
            "pirate": ["tricorn_hat", "eye_patch", "belt", "bandana", "boots"],
            "animal": ["ears", "tail", "paw_gloves", "collar"],
            "knight": ["full_helmet", "chainmail", "plate_armor", "shield", "sword"],
            "wizard": ["pointed_hat", "robes", "staff", "belt_pouches", "amulet"]
        }
        
        base_accessories = archetype_accessories.get(archetype, ["belt", "boots"])
        
        # Add accessories from input
        result_accessories = list(accessories_list)
        
        # Add archetype defaults if not already present
        for acc in base_accessories:
            if acc not in result_accessories:
                result_accessories.append(acc)
        
        return result_accessories[:8]  # Limit to 8 accessories
    
    def _generate_symbol(self, symbol_spec, archetype: str) -> Optional[Dict[str, Dict[str, str]]]:
        """Generate symbol placement."""
        
        if not symbol_spec or not symbol_spec.location:
            # Default symbols by archetype
            archetype_symbols = {
                "samurai": {"chest_center": {"type": "mon", "palette": "accents", "size": "medium"}},
                "cyberpunk": {"shoulder": {"type": "circuit", "palette": "accents", "size": "small"}},
                "pirate": {"chest_center": {"type": "skull", "palette": "secondary", "size": "medium"}},
                "knight": {"chest_center": {"type": "heraldic", "palette": "primary", "size": "large"}},
                "wizard": {"chest_center": {"type": "rune", "palette": "accents", "size": "medium"}}
            }
            return archetype_symbols.get(archetype)
        
        return {
            symbol_spec.location: {
                "type": symbol_spec.style or "generic",
                "palette": "accents",
                "size": symbol_spec.size or "medium"
            }
        }
    
    def _generate_wow_knobs(self, wow_emphasis) -> Dict[str, float]:
        """Generate wow knobs based on emphasis."""
        
        return {
            "contrast_boost": min(wow_emphasis.contrast * 0.8, 1.0),
            "saturation_boost": min(wow_emphasis.depth * 0.6, 1.0), 
            "overlay_complexity": min(wow_emphasis.accessories * 0.9, 1.0),
            "face_expressiveness": 0.5  # Default middle value
        }


class OpenAIClient:
    """
    Real OpenAI client for production use.
    Uncomment and configure when ready to use real LLM.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            logger.warning("OpenAI API key not found. Using mock client.")
            raise ValueError("OpenAI API key required")
        
        # self.client = openai.OpenAI(api_key=self.api_key)
        self.model = "gpt-4"
    
    async def generate_style_spec(self, normalized_prompt: NormalizedPrompt) -> Dict[str, Any]:
        """Generate style spec using OpenAI."""
        system_prompt = load_system_prompt()
        user_message = json.dumps(normalized_prompt.dict(), indent=2)
        
        try:
            # Uncomment when using real OpenAI
            # response = await self.client.chat.completions.create(
            #     model=self.model,
            #     messages=[
            #         {"role": "system", "content": system_prompt},
            #         {"role": "user", "content": user_message}
            #     ],
            #     temperature=0.7,
            #     max_tokens=2000
            # )
            # 
            # content = response.choices[0].message.content
            # return json.loads(content)
            
            # For now, fallback to mock
            mock_client = MockLLMClient()
            return await mock_client.generate_style_spec(normalized_prompt)
            
        except Exception as e:
            logger.error(f"OpenAI API call failed: {e}")
            # Fallback to mock client
            mock_client = MockLLMClient()
            return await mock_client.generate_style_spec(normalized_prompt)


def get_llm_client() -> MockLLMClient:
    """
    Factory function to get the appropriate LLM client.
    Returns mock client for now, can be configured to return OpenAI client.
    """
    # For now, always return mock client
    # In production, you could check environment variables to decide
    # if os.getenv("USE_OPENAI") == "true":
    #     try:
    #         return OpenAIClient()
    #     except ValueError:
    #         logger.warning("Failed to initialize OpenAI client, using mock")
    
    return MockLLMClient()


async def generate_style_spec(normalized_prompt: NormalizedPrompt) -> StyleSpec:
    """
    Main function to generate a style specification from a normalized prompt.
    
    Args:
        normalized_prompt: The input from Step 1
        
    Returns:
        Complete StyleSpec for the character
        
    Raises:
        ValueError: If generation fails
    """
    start_time = time.time()
    
    try:
        # Get LLM client
        client = get_llm_client()
        
        # Generate the spec
        spec_data = await client.generate_style_spec(normalized_prompt)
        
        # Validate using Pydantic
        style_spec = StyleSpec(**spec_data)
        
        processing_time = int((time.time() - start_time) * 1000)
        logger.info(f"Generated style spec in {processing_time}ms")
        
        return style_spec
        
    except Exception as e:
        logger.error(f"Failed to generate style spec: {e}")
        raise ValueError(f"Style spec generation failed: {e}")
