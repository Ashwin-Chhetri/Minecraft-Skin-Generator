"""
Step 3: UV Layout Planner (Backward Compatible)

This module provides backward compatibility for existing code while integrating
with the new PaintPlan v2 architecture. It wraps the new modular system
and provides legacy interfaces for existing applications.
"""

import json
import logging
import asyncio
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from pathlib import Path
from enum import Enum
import os

# Import the new v2 system components
from .planner import generate_paint_plan as generate_paint_plan_v2
from .paintplan import PaintPlan as PaintPlanV2, Assignment, PaintOp

# Configure logging
logger = logging.getLogger("step3-uv-planner-legacy")

class SymmetryMode(Enum):
    """Symmetry modes for mirroring body parts."""
    MIRROR = "mirror"
    ASYMMETRIC = "asymmetric"
    UNIFORM = "uniform"

class LayerType(Enum):
    """UV layer types."""
    BASE = "base"
    OVERLAY = "overlay"

@dataclass
class PaintOperation:
    """Legacy paint operation format."""
    operation: str
    style: str
    params: Dict[str, Any] = field(default_factory=dict)
    
    def to_list(self) -> List[str]:
        """Convert to list format for JSON output."""
        result = [self.operation, self.style]
        for key, value in self.params.items():
            result.append(f"{key}={value}")
        return result

@dataclass
class PartAssignment:
    """Legacy part assignment format."""
    part: str
    operations: List[PaintOperation] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON output."""
        return {
            "part": self.part,
            "ops": [op.to_list() for op in self.operations]
        }

@dataclass
class PaintPlan:
    """Legacy paint plan format."""
    assignments: List[PartAssignment] = field(default_factory=list)
    constraints: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON output."""
        return {
            "assignments": [assignment.to_dict() for assignment in self.assignments],
            "constraints": self.constraints,
            "metadata": self.metadata
        }

class UVLayoutPlanner:
    """
    UV Layout Planner with backward compatibility.
    
    Wraps the new PaintPlan v2 system while providing the legacy interface
    for existing applications that depend on the original API.
    """
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4"):
        """Initialize the planner."""
        self.logger = logging.getLogger("step3-uv-planner-legacy")
        self.logger.info("Initializing legacy-compatible UV Layout Planner v2")
        
    async def generate_paint_plan(self, style_spec: Dict[str, Any]) -> PaintPlan:
        """
        Generate a paint plan using the new v2 system.
        
        Args:
            style_spec: StyleSpec from Step 2
            
        Returns:
            Legacy PaintPlan object
        """
        try:
            # Use the new v2 system
            paint_plan_dict = generate_paint_plan_v2(
                style_spec=style_spec,
                use_llm=os.getenv("USE_STEP3_LLM", "True").lower() == "true"
            )
            
            # Convert v2 format to legacy format
            legacy_plan = self._convert_v2_to_legacy(paint_plan_dict)
            
            self.logger.info(f"Generated legacy-compatible paint plan with {len(legacy_plan.assignments)} assignments")
            return legacy_plan
            
        except Exception as e:
            self.logger.error(f"Paint plan generation failed: {e}")
            return self._create_fallback_paint_plan(style_spec)
    
    def generate_paint_plan_sync(self, style_spec: Dict[str, Any]) -> PaintPlan:
        """Synchronous wrapper for generate_paint_plan."""
        return asyncio.run(self.generate_paint_plan(style_spec))
    
    def _convert_v2_to_legacy(self, paint_plan_dict: Dict[str, Any]) -> PaintPlan:
        """Convert PaintPlan v2 format to legacy format."""
        legacy_assignments = []
        
        for assignment_data in paint_plan_dict.get("assignments", []):
            # Handle both v2 format and potential legacy format
            if isinstance(assignment_data, dict):
                if "part_id" in assignment_data:
                    # v2 format
                    part_id = assignment_data["part_id"]
                    paint_op_data = assignment_data["paint_op"]
                    
                    # Convert paint operation
                    operation = paint_op_data["type"]
                    style = paint_op_data.get("color", "#FFFFFF")
                    params = {k: v for k, v in paint_op_data.items() if k not in ["type", "color"]}
                    
                    legacy_op = PaintOperation(operation, style, params)
                    legacy_assignment = PartAssignment(part_id, [legacy_op])
                    legacy_assignments.append(legacy_assignment)
                elif "part" in assignment_data:
                    # Already legacy format
                    part_id = assignment_data["part"]
                    operations = []
                    for op_list in assignment_data.get("ops", []):
                        if len(op_list) >= 2:
                            operation = op_list[0]
                            style = op_list[1]
                            params = {}
                            for param_str in op_list[2:]:
                                if "=" in param_str:
                                    key, value = param_str.split("=", 1)
                                    params[key] = value
                            operations.append(PaintOperation(operation, style, params))
                    
                    if operations:
                        legacy_assignment = PartAssignment(part_id, operations)
                        legacy_assignments.append(legacy_assignment)
        
        # Legacy constraints
        constraints = {
            "java_base_opaque": True,
            "overlay_transparent_ok": True,
            "symmetry_mode": "mirror",
            "version": "legacy_compat"
        }
        
        # Legacy metadata
        metadata = paint_plan_dict.get("metadata", {})
        metadata.update({
            "generation_version": "2.0-legacy",
            "uv_template": "minecraft_64x64",
            "legacy_compatible": True
        })
        
        return PaintPlan(
            assignments=legacy_assignments,
            constraints=constraints,
            metadata=metadata
        )
    
    def _create_fallback_paint_plan(self, style_spec: Dict[str, Any]) -> PaintPlan:
        """Create a fallback paint plan if everything fails."""
        self.logger.warning("Creating fallback paint plan")
        
        # Basic assignments for compatibility
        assignments = [
            PartAssignment("head.base.front", [
                PaintOperation("solid", "#DBAC75", {"type": "skin"})
            ]),
            PartAssignment("body.base.front", [
                PaintOperation("solid", "#8B4513", {"type": "clothing"})
            ])
        ]
        
        constraints = {
            "java_base_opaque": True,
            "fallback_mode": True
        }
        
        metadata = {
            "generation_version": "2.0-fallback",
            "uv_template": "minecraft_64x64"
        }
        
        return PaintPlan(assignments=assignments, constraints=constraints, metadata=metadata)
    
    def save_paint_plan(self, paint_plan: PaintPlan, filepath: Optional[str] = None) -> str:
        """Save paint plan to JSON file."""
        if filepath is None:
            archetype_name = paint_plan.metadata.get("archetype", "default")
            filepath = f"paint_plan_legacy_{archetype_name}.json"
        
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(paint_plan.to_dict(), f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"Legacy paint plan saved to {filepath}")
        return str(filepath)


# Legacy compatibility classes
class UVPlanner:
    """Legacy compatibility class."""
    
    def __init__(self):
        """Initialize legacy UV planner."""
        self.logger = logging.getLogger("step3-uv-planner-legacy-compat")
        self.llm_planner = UVLayoutPlanner()
    
    def generate_uv_plan(self, normalized_prompt: Dict[str, Any], style_spec: Dict[str, Any]) -> Dict[str, Any]:
        """Legacy method that wraps the new planner."""
        paint_plan = self.llm_planner.generate_paint_plan_sync(style_spec)
        return paint_plan.to_dict()


def generate_uv_plan(normalized_prompt: Dict[str, Any], style_spec: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate a paint plan from StyleSpec (main Step 3 function).
    
    LEGACY INTERFACE: This function provides backward compatibility.
    New code should use the v2 system directly.
    
    Args:
        normalized_prompt: Output from Step 1 (ignored for compatibility)
        style_spec: Output from Step 2 (style specification)
        
    Returns:
        Paint plan as dictionary with UV part assignments
    """
    logger.info("Using legacy generate_uv_plan interface (normalized_prompt ignored)")
    
    try:
        # Use the new v2 system internally
        paint_plan_dict = generate_paint_plan_v2(
            style_spec=style_spec,
            use_llm=os.getenv("USE_STEP3_LLM", "True").lower() == "true"
        )
        
        # Convert to legacy format
        planner = UVLayoutPlanner()
        legacy_plan = planner._convert_v2_to_legacy(paint_plan_dict)
        
        return legacy_plan.to_dict()
        
    except Exception as e:
        logger.error(f"Legacy paint plan generation failed: {e}")
        
        # Fallback
        planner = UVLayoutPlanner()
        fallback_plan = planner._create_fallback_paint_plan(style_spec)
        return fallback_plan.to_dict()


# Example usage and testing
if __name__ == "__main__":
    print("Step 3: UV Layout Planner v2 (Legacy Compatible)")
    print("=" * 50)
    
    # Example StyleSpec from Step 2
    example_style_spec = {
        "model": "steve",
        "archetype": {
            "name": "medieval_knight",
            "traits": ["armored", "helmeted", "noble"]
        },
        "base_colors": {
            "primary": "#8B4513",
            "secondary": "#4169E1",
            "skin": "#DBAC75"
        },
        "accent_colors": {
            "primary": "#C0C0C0",
            "secondary": "#2F1B14"
        }
    }
    
    try:
        # Test new v2 system directly
        print("Testing PaintPlan v2 system...")
        paint_plan_v2 = generate_paint_plan_v2(example_style_spec, use_llm=False)
        print(f"✅ v2 system: {len(paint_plan_v2['assignments'])} assignments")
        
        # Test legacy compatibility
        print("Testing legacy compatibility...")
        legacy_plan = generate_uv_plan({}, example_style_spec)
        print(f"✅ Legacy system: {len(legacy_plan['assignments'])} assignments")
        
        # Test class-based interface
        print("Testing class-based interface...")
        planner = UVLayoutPlanner()
        class_plan = planner.generate_paint_plan_sync(example_style_spec)
        print(f"✅ Class interface: {len(class_plan.assignments)} assignments")
        
        print("\n🎉 All compatibility tests passed!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        print("This may be expected if dependencies are missing")
