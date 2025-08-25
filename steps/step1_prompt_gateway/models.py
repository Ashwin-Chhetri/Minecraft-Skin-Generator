# prompt_gateway/models.py
"""
Pydantic Models for Prompt Normalization Step (Step 1)

This module defines the data models used specifically for the prompt normalization stage
of the Minecraft Skin Generator pipeline. Each pipeline step should have its own models
to ensure clear interfaces and proper validation.
"""

from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum
from datetime import datetime


class ModelHint(str, Enum):
    """Minecraft model types"""
    STEVE = "steve"
    ALEX = "alex"


class ColorIntent(BaseModel):
    """Color categorization for the character design."""
    primary: List[str] = Field(default_factory=list, description="Main colors for the design")
    secondary: List[str] = Field(default_factory=list, description="Supporting colors")
    accents: List[str] = Field(default_factory=list, description="Accent/highlight colors")


class WowEmphasis(BaseModel):
    """Design emphasis values (0.0-1.0 range)."""
    depth: float = Field(0.0, ge=0.0, le=1.0, description="3D depth and layering emphasis")
    accessories: float = Field(0.0, ge=0.0, le=1.0, description="Accessory detail emphasis")
    contrast: float = Field(0.0, ge=0.0, le=1.0, description="Color/visual contrast emphasis")


class SymbolSpec(BaseModel):
    """Optional symbol/emblem specification."""
    location: Optional[str] = Field(None, description="e.g. chest_center, back, shoulder")
    style: Optional[str] = Field(None, description="e.g. mon, rune, abstract")
    size: Optional[str] = Field(None, description="small, medium, large")


# --- Step 1 Input Models ---

class RawPrompt(BaseModel):
    """
    The input request model for the Prompt Gateway (Step 1).
    Contains the user's raw prompt and optional metadata.
    """
    prompt: str = Field(..., min_length=1, max_length=1000, description="User's raw prompt")
    model_hint: Optional[ModelHint] = Field(None, description="Minecraft model preference")
    user_id: Optional[str] = Field(None, description="Optional user identifier")

    class Config:
        json_schema_extra = {
            "example": {
                "prompt": "cute fox with blue jacket and katana",
                "model_hint": "steve",
                "user_id": "user123"
            }
        }


# --- Step 1 Output Models ---

class NormalizedPrompt(BaseModel):
    """
    The normalized, structured representation of a user's prompt.
    This is the core output schema for the Prompt Gateway (Step 1).
    """
    # Core character description
    theme: str = Field(..., description="Broad character archetype")
    vibe: List[str] = Field(default_factory=list, description="Emotional tones")
    species: Optional[str] = Field(None, description="Character species/type")
    
    # Visual design elements
    color_intent: ColorIntent = Field(default_factory=ColorIntent, description="Color categorization")
    materials: List[str] = Field(default_factory=list, description="Textures and materials")
    
    # Clothing and accessories
    base_layer: List[str] = Field(default_factory=list, description="Core clothing/armor")
    overlay_layer: List[str] = Field(default_factory=list, description="Additional layers")
    accessories: List[str] = Field(default_factory=list, description="Extra items and decorations")
    
    # Character details
    face_expression: Optional[str] = Field(None, description="Facial mood/expression")
    cute_scale: float = Field(0.5, ge=0.0, le=1.0, description="Cute vs serious scale")
    
    # Design emphasis
    wow_emphasis: WowEmphasis = Field(default_factory=WowEmphasis, description="Design priorities")
    symbol: Optional[SymbolSpec] = Field(None, description="Optional emblem/symbol")
    
    # Metadata
    model_hint: Optional[str] = Field("steve", description="Minecraft model type")
    seed_hint: Optional[int] = Field(None, description="Deterministic seed for reproducibility")
    raw_prompt: str = Field(..., description="Original user input")

    class Config:
        json_schema_extra = {
            "example": {
                "theme": "cute fox warrior",
                "vibe": ["cute", "fierce"],
                "species": "anthropomorphic fox",
                "color_intent": {
                    "primary": ["blue", "white"],
                    "secondary": ["silver"],
                    "accents": ["gold"]
                },
                "materials": ["wool", "metal"],
                "base_layer": ["tunic"],
                "overlay_layer": ["jacket"],
                "accessories": ["katana", "belt"],
                "face_expression": "determined smile",
                "cute_scale": 0.8,
                "wow_emphasis": {
                    "depth": 0.7,
                    "accessories": 0.9,
                    "contrast": 0.6
                },
                "symbol": {
                    "location": "chest_center",
                    "style": "paw_print",
                    "size": "small"
                },
                "model_hint": "steve",
                "seed_hint": 123456789,
                "raw_prompt": "cute fox with blue jacket and katana"
            }
        }


# --- Pipeline Interface Models ---

class Step1ProcessingInfo(BaseModel):
    """Processing metadata for Step 1"""
    llm_used: Optional[str] = Field(None, description="LLM model used")
    fallback_used: bool = Field(False, description="Whether fallback parser was used")
    processing_time_ms: Optional[int] = Field(None, description="Processing time in milliseconds")
    safety_checks_passed: bool = Field(True, description="Whether content passed safety filters")


class Step1Output(BaseModel):
    """
    Standardized output format for Step 1 (Prompt Normalization).
    This is what gets passed to Step 2 in the pipeline.
    """
    # Pipeline metadata
    step: str = Field("prompt_normalization", description="Pipeline step identifier")
    version: str = Field("1.0", description="Step output format version")
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat(), description="Processing timestamp")
    
    # Step 1 specific data
    data: NormalizedPrompt = Field(..., description="Normalized prompt data")
    processing_info: Step1ProcessingInfo = Field(default_factory=Step1ProcessingInfo, description="Processing metadata")

    class Config:
        json_schema_extra = {
            "example": {
                "step": "prompt_normalization",
                "version": "1.0",
                "timestamp": "2025-08-19T12:34:56.789Z",
                "data": {
                    # ... NormalizedPrompt example ...
                },
                "processing_info": {
                    "llm_used": "deepseek-r1:1.5b",
                    "fallback_used": False,
                    "processing_time_ms": 3500,
                    "safety_checks_passed": True
                }
            }
        }


# --- Error Models ---

class PromptNormalizationError(BaseModel):
    """Error response for prompt normalization failures"""
    error_type: str = Field(..., description="Type of error")
    message: str = Field(..., description="Human-readable error message")
    details: Optional[str] = Field(None, description="Additional error details")
    blocked_pattern: Optional[str] = Field(None, description="Pattern that triggered content blocking")

    class Config:
        json_schema_extra = {
            "example": {
                "error_type": "content_blocked",
                "message": "Content contains inappropriate material",
                "details": "Sexual content detected",
                "blocked_pattern": "(?i)\\b(nude|naked|sex|porn)\\b"
            }
        }


class ErrorResponse(BaseModel):
    """Generic error response model for API errors."""
    detail: str = Field(..., description="Error description")
    error_code: Optional[str] = Field(None, description="Error code")
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat(), description="Error timestamp")


class HealthResponse(BaseModel):
    """Health check response model."""
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="API version")
    llm_status: str = Field(..., description="LLM connectivity status")
    uptime: float = Field(..., description="Service uptime in seconds")
