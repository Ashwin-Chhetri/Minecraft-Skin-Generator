"""
UV Mapping utilities for Minecraft skin texture coordinates.

Provides canonical UV region lookups from the 64x64 texture template.
"""

import json
import os
from pathlib import Path
from typing import Dict, Any

# Load UV mapping data
_UV_MAPPING_PATH = Path(__file__).parent.parent / "assets" / "uv_mapping.json"

with open(_UV_MAPPING_PATH, 'r') as f:
    _UV_DATA = json.load(f)

# Build reverse lookup for part aliases
PART_ALIASES = {}
UV_COORDS = {}

def _build_mappings():
    """Build canonical part mappings and coordinate lookups."""
    for body_part, layers in _UV_DATA.items():
        for layer, faces in layers.items():
            for face, data in faces.items():
                # Canonical part ID
                canonical_id = f"{body_part}.{layer}.{face}"
                
                # Extract coordinates [x1, y1, x2, y2] -> {x, y, width, height}
                coords = data["coords"]
                uv_region = {
                    "x": coords[0],
                    "y": coords[1], 
                    "width": coords[2] - coords[0],
                    "height": coords[3] - coords[1]
                }
                
                # Store mappings
                UV_COORDS[canonical_id] = uv_region
                PART_ALIASES[data["label"]] = canonical_id
                PART_ALIASES[canonical_id] = canonical_id  # Self-mapping

# Initialize mappings
_build_mappings()


def normalize_part_id(alias: str) -> str:
    """
    Normalize a part alias to canonical part ID.
    
    Args:
        alias: Part alias like "H_F", "head.base.front", etc.
        
    Returns:
        Canonical part ID like "head.base.front"
        
    Raises:
        KeyError: If alias is not recognized
    """
    if alias in PART_ALIASES:
        return PART_ALIASES[alias]
    raise KeyError(f"Unknown part alias: {alias}")


def uv_for(part_id: str) -> Dict[str, int]:
    """
    Get UV coordinates for a part ID.
    
    Args:
        part_id: Part ID like "head.base.front" or alias like "H_F"
        
    Returns:
        Dict with keys: x, y, width, height
        
    Raises:
        KeyError: If part_id is not recognized
    """
    canonical_id = normalize_part_id(part_id)
    if canonical_id in UV_COORDS:
        return UV_COORDS[canonical_id].copy()
    raise KeyError(f"No UV coordinates found for part: {canonical_id}")


def get_all_parts() -> Dict[str, Dict[str, int]]:
    """Get all available parts and their UV coordinates."""
    return UV_COORDS.copy()


def validate_uv_region(uv_region: Dict[str, int]) -> bool:
    """
    Validate that UV region coordinates are within valid range.
    
    Args:
        uv_region: Dict with x, y, width, height
        
    Returns:
        True if valid, False otherwise
    """
    if not all(key in uv_region for key in ['x', 'y', 'width', 'height']):
        return False
        
    x, y, w, h = uv_region['x'], uv_region['y'], uv_region['width'], uv_region['height']
    
    # Check bounds (64x64 texture)
    if x < 0 or y < 0 or w <= 0 or h <= 0:
        return False
    if x + w > 64 or y + h > 64:
        return False
        
    return True
