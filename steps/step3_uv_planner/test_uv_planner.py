"""
Unit tests for Step 3: UV Layout Planner v2

Tests the new coordinate-accurate PaintPlan v2 architecture including:
- UV coordinate resolution and validation
- PaintPlan data contracts and serialization
- LLM integration with fallback modes
- Collision resolution and symmetry handling
- End-to-end paint plan generation
"""

import pytest
import json
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch, AsyncMock
from typing import Dict, Any

# Import the modules we're testing
from steps.step3_uv_planner.uv_mapping import uv_for, normalize_part_id, validate_uv_region
from steps.step3_uv_planner.paintplan import PaintOp, Assignment, PaintPlan
from steps.step3_uv_planner.llm_planner import propose_assignments
from steps.step3_uv_planner.planner import generate_paint_plan


class TestUVMapping:
    """Test UV coordinate mapping functionality."""
    
    def test_uv_for_canonical_part_ids(self):
        """Test UV lookup for canonical part IDs."""
        # Test head front face
        coords = uv_for("head.base.front")
        assert coords is not None
        assert len(coords) == 4  # x, y, width, height
        assert all(isinstance(c, int) for c in coords)
        
        # Test body overlay
        coords = uv_for("body.overlay.back")
        assert coords is not None
        
    def test_uv_for_aliases(self):
        """Test UV lookup for aliased part names."""
        # Test common aliases
        coords_alias = uv_for("H_F")  # head front
        coords_canonical = uv_for("head.base.front")
        assert coords_alias == coords_canonical
        
        coords_alias = uv_for("B_B")  # body back
        coords_canonical = uv_for("body.base.back")
        assert coords_alias == coords_canonical
        
    def test_normalize_part_id(self):
        """Test part ID normalization."""
        assert normalize_part_id("H_F") == "head.base.front"
        assert normalize_part_id("head.base.front") == "head.base.front"
        assert normalize_part_id("ARM_R_O_T") == "arm_right.overlay.top"
        
    def test_validate_uv_region(self):
        """Test UV region validation."""
        # Valid region
        assert validate_uv_region(8, 8, 8, 8) == True
        
        # Invalid regions
        assert validate_uv_region(-1, 8, 8, 8) == False  # negative x
        assert validate_uv_region(8, 8, 100, 8) == False  # width exceeds bounds
        assert validate_uv_region(60, 60, 8, 8) == False  # exceeds 64x64 template
        
    def test_uv_for_invalid_part(self):
        """Test UV lookup for invalid part IDs."""
        assert uv_for("invalid.part.name") is None
        assert uv_for("") is None
        assert uv_for(None) is None


class TestPaintPlanDataContracts:
    """Test PaintPlan v2 data contracts."""
    
    def test_paint_op_creation(self):
        """Test PaintOp creation and validation."""
        op = PaintOp(
            type="solid",
            color="#FF0000",
            opacity=0.8
        )
        assert op.type == "solid"
        assert op.color == "#FF0000"
        assert op.opacity == 0.8
        assert op.z_index == 0  # default
        
    def test_paint_op_serialization(self):
        """Test PaintOp serialization."""
        op = PaintOp(type="gradient", color="#00FF00", opacity=1.0, z_index=5)
        op_dict = op.to_dict()
        
        expected = {
            "type": "gradient",
            "color": "#00FF00", 
            "opacity": 1.0,
            "z_index": 5
        }
        assert op_dict == expected
        
        # Test round-trip
        op_restored = PaintOp.from_dict(op_dict)
        assert op_restored.type == op.type
        assert op_restored.color == op.color
        assert op_restored.opacity == op.opacity
        assert op_restored.z_index == op.z_index
        
    def test_assignment_creation(self):
        """Test Assignment creation with UV coordinates."""
        paint_op = PaintOp(type="solid", color="#0000FF")
        assignment = Assignment(
            part_id="head.base.front",
            uv_region=(8, 8, 8, 8),
            paint_op=paint_op
        )
        
        assert assignment.part_id == "head.base.front"
        assert assignment.uv_region == (8, 8, 8, 8)
        assert assignment.paint_op.color == "#0000FF"
        
    def test_assignment_serialization(self):
        """Test Assignment serialization."""
        paint_op = PaintOp(type="pattern", color="#FFFF00")
        assignment = Assignment("body.base.front", (20, 20, 8, 12), paint_op)
        
        assignment_dict = assignment.to_dict()
        assert "part_id" in assignment_dict
        assert "uv_region" in assignment_dict
        assert "paint_op" in assignment_dict
        assert assignment_dict["paint_op"]["color"] == "#FFFF00"
        
        # Test round-trip
        assignment_restored = Assignment.from_dict(assignment_dict)
        assert assignment_restored.part_id == assignment.part_id
        assert assignment_restored.uv_region == assignment.uv_region
        assert assignment_restored.paint_op.color == assignment.paint_op.color
        
    def test_paint_plan_creation(self):
        """Test PaintPlan creation and validation."""
        assignments = [
            Assignment("head.base.front", (8, 8, 8, 8), PaintOp("solid", "#FF0000")),
            Assignment("body.base.front", (20, 20, 8, 12), PaintOp("gradient", "#00FF00"))
        ]
        
        plan = PaintPlan(
            assignments=assignments,
            seed=42,
            metadata={"archetype": "warrior"}
        )
        
        assert len(plan.assignments) == 2
        assert plan.seed == 42
        assert plan.metadata["archetype"] == "warrior"
        
    def test_paint_plan_serialization(self):
        """Test PaintPlan serialization."""
        assignments = [
            Assignment("head.base.front", (8, 8, 8, 8), PaintOp("solid", "#FF0000")),
        ]
        plan = PaintPlan(assignments, seed=123, metadata={"test": True})
        
        plan_dict = plan.to_dict()
        assert "assignments" in plan_dict
        assert "seed" in plan_dict
        assert "metadata" in plan_dict
        assert plan_dict["seed"] == 123
        
        # Test round-trip
        plan_restored = PaintPlan.from_dict(plan_dict)
        assert len(plan_restored.assignments) == len(plan.assignments)
        assert plan_restored.seed == plan.seed
        assert plan_restored.metadata == plan.metadata


class TestLLMPlanner:
    """Test LLM integration and fallback functionality."""
    
    @patch('steps.step3_uv_planner.llm_planner.OpenAI')
    def test_llm_api_call_success(self, mock_openai_class):
        """Test successful LLM API call."""
        # Mock OpenAI response
        mock_client = Mock()
        mock_openai_class.return_value = mock_client
        
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = json.dumps([
            {
                "part_id": "head.base.front",
                "paint_type": "solid",
                "color": "#FF0000",
                "reasoning": "Main color for head"
            }
        ])
        mock_client.chat.completions.create.return_value = mock_response
        
        # Test LLM call
        style_spec = {"base_color": "#FF0000", "archetype": "warrior"}
        assignments = propose_assignments(style_spec, use_llm=True)
        
        assert len(assignments) > 0
        assert assignments[0].part_id == "head.base.front"
        assert assignments[0].paint_op.color == "#FF0000"
        
    @patch('steps.step3_uv_planner.llm_planner.OpenAI')
    def test_llm_api_call_failure_fallback(self, mock_openai_class):
        """Test LLM API failure triggers fallback."""
        # Mock OpenAI to raise exception
        mock_openai_class.side_effect = Exception("API Error")
        
        style_spec = {"base_color": "#00FF00", "archetype": "mage"}
        assignments = propose_assignments(style_spec, use_llm=True)
        
        # Should still get assignments from fallback
        assert len(assignments) > 0
        assert all(isinstance(a, Assignment) for a in assignments)
        
    def test_deterministic_fallback_mode(self):
        """Test deterministic fallback mode."""
        style_spec = {"base_color": "#0000FF", "archetype": "archer"}
        
        # Test without LLM
        assignments1 = propose_assignments(style_spec, use_llm=False, seed=42)
        assignments2 = propose_assignments(style_spec, use_llm=False, seed=42)
        
        # Should be deterministic
        assert len(assignments1) == len(assignments2)
        for a1, a2 in zip(assignments1, assignments2):
            assert a1.part_id == a2.part_id
            assert a1.paint_op.color == a2.paint_op.color


class TestPaintPlanGeneration:
    """Test end-to-end paint plan generation."""
    
    def test_generate_paint_plan_basic(self):
        """Test basic paint plan generation."""
        style_spec = {
            "base_color": "#8B4513",
            "accent_color": "#FFD700", 
            "archetype": "warrior",
            "overlay_complexity": 0.6
        }
        
        paint_plan = generate_paint_plan(style_spec, seed=42, use_llm=False)
        
        assert isinstance(paint_plan, dict)
        assert "assignments" in paint_plan
        assert "seed" in paint_plan
        assert "metadata" in paint_plan
        assert len(paint_plan["assignments"]) > 0
        
    def test_generate_paint_plan_with_seed(self):
        """Test paint plan generation with seed for reproducibility."""
        style_spec = {"base_color": "#FF0000", "archetype": "mage"}
        
        plan1 = generate_paint_plan(style_spec, seed=123, use_llm=False)
        plan2 = generate_paint_plan(style_spec, seed=123, use_llm=False)
        
        # Should be identical
        assert plan1["seed"] == plan2["seed"]
        assert len(plan1["assignments"]) == len(plan2["assignments"])
        
    def test_generate_paint_plan_symmetry_handling(self):
        """Test automatic symmetry handling for limbs."""
        style_spec = {"base_color": "#00FF00", "archetype": "warrior"}
        
        paint_plan = generate_paint_plan(style_spec, seed=42, use_llm=False)
        assignments = paint_plan["assignments"]
        
        # Check for symmetrical assignments (arms/legs)
        left_parts = [a for a in assignments if "left" in a["part_id"]]
        right_parts = [a for a in assignments if "right" in a["part_id"]]
        
        # If we have left/right assignments, they should be symmetrical
        if left_parts and right_parts:
            assert len(left_parts) == len(right_parts)
            
    def test_generate_paint_plan_collision_resolution(self):
        """Test collision resolution prevents overlapping assignments."""
        style_spec = {
            "base_color": "#0000FF",
            "accent_color": "#FFFF00",
            "archetype": "mage",
            "overlay_complexity": 0.9  # High complexity = more assignments
        }
        
        paint_plan = generate_paint_plan(style_spec, seed=42, use_llm=False)
        assignments = paint_plan["assignments"]
        
        # Check no overlapping UV regions for same part
        part_regions = {}
        for assignment in assignments:
            part_id = assignment["part_id"]
            uv_region = tuple(assignment["uv_region"])
            
            if part_id not in part_regions:
                part_regions[part_id] = []
            part_regions[part_id].append(uv_region)
        
        # Verify no overlaps within each part
        for part_id, regions in part_regions.items():
            for i, region1 in enumerate(regions):
                for j, region2 in enumerate(regions):
                    if i != j:
                        # Check if regions overlap
                        x1, y1, w1, h1 = region1
                        x2, y2, w2, h2 = region2
                        
                        overlap = not (x1 + w1 <= x2 or x2 + w2 <= x1 or 
                                     y1 + h1 <= y2 or y2 + h2 <= y1)
                        assert not overlap, f"Overlapping regions in {part_id}: {region1} and {region2}"
                        
    def test_generate_paint_plan_z_index_ordering(self):
        """Test z-index ordering for layering."""
        style_spec = {"base_color": "#FF00FF", "archetype": "archer"}
        
        paint_plan = generate_paint_plan(style_spec, seed=42, use_llm=False)
        assignments = paint_plan["assignments"]
        
        # Check z-index values are reasonable
        z_indices = [a["paint_op"]["z_index"] for a in assignments]
        assert all(isinstance(z, int) for z in z_indices)
        assert all(z >= 0 for z in z_indices)


class TestIntegration:
    """Integration tests for the complete system."""
    
    def test_cli_style_integration(self):
        """Test integration with various style specifications."""
        test_cases = [
            {
                "name": "warrior",
                "style_spec": {
                    "base_color": "#8B4513",
                    "accent_color": "#FFD700",
                    "archetype": "warrior",
                    "overlay_complexity": 0.7
                }
            },
            {
                "name": "mage", 
                "style_spec": {
                    "base_color": "#4B0082",
                    "accent_color": "#9370DB",
                    "archetype": "mage",
                    "overlay_complexity": 0.9
                }
            },
            {
                "name": "archer",
                "style_spec": {
                    "base_color": "#228B22",
                    "accent_color": "#8FBC8F", 
                    "archetype": "archer",
                    "overlay_complexity": 0.5
                }
            }
        ]
        
        for test_case in test_cases:
            paint_plan = generate_paint_plan(
                test_case["style_spec"], 
                seed=42, 
                use_llm=False
            )
            
            # Validate structure
            assert "assignments" in paint_plan
            assert "metadata" in paint_plan
            assert "seed" in paint_plan
            
            # Validate assignments have coordinates
            for assignment in paint_plan["assignments"]:
                assert "part_id" in assignment
                assert "uv_region" in assignment
                assert "paint_op" in assignment
                assert len(assignment["uv_region"]) == 4
                
    def test_file_serialization_round_trip(self):
        """Test save/load round-trip for paint plans."""
        style_spec = {"base_color": "#123456", "archetype": "test"}
        
        # Generate paint plan
        original_plan = generate_paint_plan(style_spec, seed=789, use_llm=False)
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(original_plan, f, indent=2)
            temp_path = f.name
        
        try:
            # Load from file
            with open(temp_path, 'r') as f:
                loaded_plan = json.load(f)
            
            # Verify round-trip integrity
            assert loaded_plan["seed"] == original_plan["seed"]
            assert len(loaded_plan["assignments"]) == len(original_plan["assignments"])
            assert loaded_plan["metadata"] == original_plan["metadata"]
            
        finally:
            Path(temp_path).unlink()  # Clean up


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
