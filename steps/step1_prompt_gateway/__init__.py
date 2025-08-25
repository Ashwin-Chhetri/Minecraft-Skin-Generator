# prompt_gateway/__init__.py
"""
Minecraft Skin Generator - Prompt Gateway

Step 1 of the Minecraft Skin Generation Pipeline.
This package provides prompt normalization services that convert raw user text
into structured JSON data for subsequent pipeline steps.

Components:
- app.py: FastAPI web application with REST endpoints
- models.py: Pydantic data models for validation and serialization
- normalizer.py: Core prompt normalization logic with AI and fallback systems

Version: 1.0
"""

from .models import (
    RawPrompt,
    NormalizedPrompt, 
    Step1Output,
    Step1ProcessingInfo,
    ErrorResponse,
    HealthResponse,
    PromptNormalizationError
)

from .normalizer import normalize_prompt
from .app import app

__version__ = "1.0"
__author__ = "Minecraft Skin Generator Team"
__description__ = "Step 1: Prompt normalization for Minecraft skin generation pipeline"

# Export main components
__all__ = [
    "app",
    "normalize_prompt",
    "RawPrompt",
    "NormalizedPrompt",
    "Step1Output", 
    "Step1ProcessingInfo",
    "ErrorResponse",
    "HealthResponse",
    "PromptNormalizationError"
]
