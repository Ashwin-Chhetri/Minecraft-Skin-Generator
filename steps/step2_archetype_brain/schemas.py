# step2_archetype_brain/schemas.py
"""
Pydantic Models for Step 2: Archetype & Reference Brain

This module defines the data models for the StyleSpec generation stage
of the Minecraft Skin Generator pipeline.
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from enum import Enum
import re


class ModelHint(str, Enum):
    """Minecraft model types"""
    STEVE = "steve"
    ALEX = "alex"


# --- Input Models (from Step 1) ---

class ColorIntent(BaseModel):
    """Color categorization for the character design."""
    primary: List[str] = Field(default_factory=list)
    secondary: List[str] = Field(default_factory=list)
    accents: List[str] = Field(default_factory=list)


class WowEmphasis(BaseModel):
    """Design emphasis values (0.0-1.0 range)."""
    depth: float = Field(0.0, ge=0.0, le=1.0)
    accessories: float = Field(0.0, ge=0.0, le=1.0)
    contrast: float = Field(0.0, ge=0.0, le=1.0)


class SymbolSpec(BaseModel):
    """Optional symbol/emblem specification."""
    location: Optional[str] = None
    style: Optional[str] = None
    size: Optional[str] = None


class NormalizedPrompt(BaseModel):
    """Input from Step 1 - normalized prompt data."""
    theme: str
    vibe: List[str] = Field(default_factory=list)
    species: Optional[str] = None
    color_intent: ColorIntent = Field(default_factory=ColorIntent)
    materials: List[str] = Field(default_factory=list)
    base_layer: List[str] = Field(default_factory=list)
    overlay_layer: List[str] = Field(default_factory=list)
    accessories: List[str] = Field(default_factory=list)
    face_expression: Optional[str] = None
    cute_scale: float = Field(0.5, ge=0.0, le=1.0)
    wow_emphasis: WowEmphasis = Field(default_factory=WowEmphasis)
    symbol: Optional[SymbolSpec] = None
    model_hint: Optional[str] = Field("steve")
    seed_hint: Optional[int] = None
    raw_prompt: str


# --- Step 2 Output Models ---

class ColorPalette(BaseModel):
    """Color palette specification with hex colors."""
    primary: List[str] = Field(..., min_items=1, max_items=3)
    secondary: List[str] = Field(..., min_items=0, max_items=3)
    accents: List[str] = Field(..., min_items=0, max_items=3)

    @validator('primary', 'secondary', 'accents', each_item=True)
    def validate_hex_color(cls, v):
        """Validate that colors are proper hex codes."""
        if not re.match(r'^#[0-9A-Fa-f]{6}$', v):
            raise ValueError(f'Invalid hex color: {v}')
        return v.upper()


class MaterialRamp(BaseModel):
    """Material specification with color ramp and properties."""
    ramp: List[str] = Field(..., min_items=3, max_items=4, description="Color ramp from shadow to highlight")
    specular_strength: Optional[float] = Field(0.3, ge=0.0, le=1.0, description="Specular highlight strength")
    grain: Optional[str] = Field("none", description="Texture grain type")

    @validator('ramp', each_item=True)
    def validate_ramp_colors(cls, v):
        """Validate that ramp colors are proper hex codes."""
        if not re.match(r'^#[0-9A-Fa-f]{6}$', v):
            raise ValueError(f'Invalid hex color in ramp: {v}')
        return v.upper()

    @validator('grain')
    def validate_grain(cls, v):
        """Validate grain type."""
        valid_grains = {"none", "weave_fine", "weave_coarse", "crackle", "smooth", "rough", "metallic", "fabric"}
        if v not in valid_grains:
            raise ValueError(f'Invalid grain type: {v}. Must be one of {valid_grains}')
        return v


class FaceSpec(BaseModel):
    """Facial expression specification."""
    eyes: str = Field(..., description="Eye shape/expression")
    brows: str = Field(..., description="Eyebrow shape/position")
    mouth: str = Field(..., description="Mouth shape/expression")
    extras: List[str] = Field(default_factory=list, description="Additional facial features")


class SymbolPlacement(BaseModel):
    """Symbol placement specification."""
    type: str = Field(..., description="Symbol type (mon, rune, etc.)")
    palette: str = Field(..., description="Color palette to use (primary, secondary, accents)")
    size: str = Field(..., description="Symbol size (small, medium, large)")

    @validator('palette')
    def validate_palette_reference(cls, v):
        """Validate palette reference."""
        if v not in {"primary", "secondary", "accents"}:
            raise ValueError(f'Invalid palette reference: {v}. Must be primary, secondary, or accents')
        return v

    @validator('size')
    def validate_size(cls, v):
        """Validate size."""
        if v not in {"small", "medium", "large"}:
            raise ValueError(f'Invalid size: {v}. Must be small, medium, or large')
        return v


class WowKnobs(BaseModel):
    """Visual enhancement parameters."""
    contrast_boost: float = Field(0.0, ge=0.0, le=1.0, description="Contrast enhancement")
    saturation_boost: float = Field(0.0, ge=0.0, le=1.0, description="Color saturation boost")
    overlay_complexity: float = Field(0.5, ge=0.0, le=1.0, description="Detail overlay complexity")
    face_expressiveness: float = Field(0.5, ge=0.0, le=1.0, description="Facial expression intensity")


class StyleSpec(BaseModel):
    """
    Complete style specification for Minecraft skin generation.
    This is the output of Step 2.
    """
    model: ModelHint = Field(..., description="Minecraft model type")
    palette: ColorPalette = Field(..., description="Color palette specification")
    materials: Dict[str, MaterialRamp] = Field(..., description="Material specifications")
    face: FaceSpec = Field(..., description="Facial expression details")
    accessories: List[str] = Field(default_factory=list, description="Accessory list")
    symbol: Optional[Dict[str, SymbolPlacement]] = Field(None, description="Symbol placements")
    wow_knobs: WowKnobs = Field(default_factory=WowKnobs, description="Visual enhancement parameters")
    seed: int = Field(..., description="Deterministic seed for reproducibility")

    class Config:
        json_schema_extra = {
            "example": {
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
        }


# --- Pipeline Interface Models ---

class Step2ProcessingInfo(BaseModel):
    """Processing metadata for Step 2"""
    llm_used: Optional[str] = Field(None, description="LLM model used")
    fallback_used: bool = Field(False, description="Whether fallback generator was used")
    processing_time_ms: Optional[int] = Field(None, description="Processing time in milliseconds")
    archetype_detected: Optional[str] = Field(None, description="Detected character archetype")


class Step2Output(BaseModel):
    """
    Standardized output format for Step 2 (Archetype & Reference Brain).
    This is what gets passed to Step 3 in the pipeline.
    """
    # Pipeline metadata
    step: str = Field("archetype_brain", description="Pipeline step identifier")
    version: str = Field("1.0", description="Step output format version")
    timestamp: str = Field(default_factory=lambda: __import__('datetime').datetime.utcnow().isoformat())
    
    # Step 2 specific data
    data: StyleSpec = Field(..., description="Style specification data")
    processing_info: Step2ProcessingInfo = Field(default_factory=Step2ProcessingInfo)

    class Config:
        json_schema_extra = {
            "example": {
                "step": "archetype_brain",
                "version": "1.0", 
                "timestamp": "2025-08-19T12:34:56.789Z",
                "data": {
                    # ... StyleSpec example ...
                },
                "processing_info": {
                    "llm_used": "gpt-4",
                    "fallback_used": False,
                    "processing_time_ms": 2800,
                    "archetype_detected": "samurai_warrior"
                }
            }
        }


# --- Error Models ---

class StyleSpecError(BaseModel):
    """Error response for style spec generation failures"""
    error_type: str = Field(..., description="Type of error")
    message: str = Field(..., description="Human-readable error message")
    details: Optional[str] = Field(None, description="Additional error details")

    class Config:
        json_schema_extra = {
            "example": {
                "error_type": "llm_generation_failed",
                "message": "Failed to generate valid style specification",
                "details": "LLM returned invalid JSON format"
            }
        }


class HealthResponse(BaseModel):
    """Health check response model."""
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="API version")
    llm_status: str = Field(..., description="LLM connectivity status")
    uptime: float = Field(..., description="Service uptime in seconds")
