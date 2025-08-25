# step2_archetype_brain/__init__.py
"""
Step 2: Archetype & Reference Brain

This module transforms normalized prompts from Step 1 into detailed style specifications
for Minecraft skin generation, including color palettes, materials, and design details.
"""

from .schemas import (
    NormalizedPrompt,
    StyleSpec,
    Step2Output,
    Step2ProcessingInfo,
    ColorPalette,
    MaterialRamp,
    FaceSpec,
    SymbolPlacement,
    WowKnobs
)

from .llm_client import generate_style_spec, get_llm_client

__version__ = "1.0.0"
__all__ = [
    "NormalizedPrompt",
    "StyleSpec", 
    "Step2Output",
    "Step2ProcessingInfo",
    "ColorPalette",
    "MaterialRamp",
    "FaceSpec",
    "SymbolPlacement",
    "WowKnobs",
    "generate_style_spec",
    "get_llm_client"
]
