"""
Main planner orchestrator for Step 3 UV Layout Planning.

Coordinates semantic assignment generation, UV mapping, collision resolution,
symmetry handling, and immersion effects.
"""

import logging
import uuid
from typing import Dict, List, Any, Optional

from .paintplan import PaintPlan, Assignment, PaintOp
from .uv_mapping import uv_for, normalize_part_id, validate_uv_region
from .llm_planner import propose_assignments

logger = logging.getLogger(__name__)


def _extract_archetype_name(style_spec: Dict[str, Any]) -> str:
    """
    Extract archetype name from StyleSpec, handling both string and dict formats.
    
    Args:
        style_spec: StyleSpec dictionary
        
    Returns:
        Archetype name as string
    """
    archetype = style_spec.get("archetype", "unknown")
    
    if isinstance(archetype, dict):
        return archetype.get("name", "unknown")
    elif isinstance(archetype, str):
        return archetype
    else:
        return "unknown"


# Priority lists for collision resolution
PART_PRIORITIES = {
    "head.overlay.front": ["visor", "visor_extra", "pauldron", "crest", "hair_highlight"],
    "head.overlay.back": ["crest", "hair_highlight"],
    "body.overlay.front": ["pauldron_heavy", "belt", "strap_diag", "pocket", "armor_panel"],
    "body.overlay.back": ["pauldron_heavy", "belt", "strap_diag"],
    "right_arm.overlay.front": ["pauldron", "gauntlet", "strap"],
    "left_arm.overlay.front": ["pauldron", "gauntlet", "strap"],
    "right_leg.overlay.front": ["belt", "strap", "boot"],
    "left_leg.overlay.front": ["belt", "strap", "boot"],
}

# Volume keywords that should go to overlay parts
OVERLAY_KEYWORDS = {
    "crest", "visor", "hair_highlight", "strap", "trim", "pauldron", 
    "belt", "armor_panel", "gauntlet", "boot", "pocket", "scabbard"
}

# Core material keywords that should go to base parts
BASE_KEYWORDS = {
    "fabric", "leather", "fur", "gradient", "solid", "skin", "face_template"
}


def _get_mirrored_part(part: str) -> Optional[str]:
    """Get the mirrored counterpart of a part."""
    if "right_arm" in part:
        return part.replace("right_arm", "left_arm")
    elif "left_arm" in part:
        return part.replace("left_arm", "right_arm")
    elif "right_leg" in part:
        return part.replace("right_leg", "left_leg")
    elif "left_leg" in part:
        return part.replace("left_leg", "right_leg")
    return None


def _should_use_overlay(ops: List[Dict]) -> bool:
    """Determine if operations should use overlay layer."""
    for op in ops:
        op_name = op[0] if isinstance(op, list) else op.get("op", "")
        if op_name in OVERLAY_KEYWORDS:
            return True
    return False


def _auto_correct_layer(part: str, ops: List[Dict]) -> str:
    """Auto-correct part to appropriate layer based on operations."""
    if _should_use_overlay(ops):
        if ".base." in part:
            corrected = part.replace(".base.", ".overlay.")
            logger.debug(f"Auto-corrected {part} -> {corrected} for overlay ops")
            return corrected
    else:
        if ".overlay." in part:
            corrected = part.replace(".overlay.", ".base.")
            logger.debug(f"Auto-corrected {part} -> {corrected} for base ops")
            return corrected
    return part


def _resolve_collisions(assignments: List[Assignment]) -> List[Assignment]:
    """Resolve collisions between assignments on the same part."""
    part_assignments = {}
    resolved = []
    
    # Group by part
    for assignment in assignments:
        part = assignment.part
        if part not in part_assignments:
            part_assignments[part] = []
        part_assignments[part].append(assignment)
    
    # Resolve collisions per part
    for part, part_list in part_assignments.items():
        if len(part_list) == 1:
            resolved.extend(part_list)
            continue
            
        # Multiple assignments for same part - resolve by priority
        priorities = PART_PRIORITIES.get(part, [])
        
        # Sort by priority (highest first)
        def get_priority(assignment):
            for op in assignment.ops:
                op_name = op.op
                if op_name in priorities:
                    return priorities.index(op_name)
            return len(priorities)  # Lowest priority for unknown ops
        
        sorted_assignments = sorted(part_list, key=get_priority)
        
        # Keep highest priority, log others
        winner = sorted_assignments[0]
        resolved.append(winner)
        
        for loser in sorted_assignments[1:]:
            op_names = [op.op for op in loser.ops]
            logger.info(f"Collision resolved: kept {[op.op for op in winner.ops]} on {part}, "
                       f"dropped {op_names}")
    
    return resolved


def _apply_symmetry(assignments: List[Assignment], mirror_limbs: bool = True) -> List[Assignment]:
    """Apply symmetry rules to create mirrored assignments."""
    if not mirror_limbs:
        return assignments
        
    result = assignments.copy()
    mirrored_count = 0
    
    for assignment in assignments:
        # Skip if asymmetric is explicitly set
        if assignment.symmetry and assignment.symmetry.get("asym"):
            continue
            
        mirrored_part = _get_mirrored_part(assignment.part)
        if mirrored_part:
            # Check if mirrored assignment already exists
            existing = any(a.part == mirrored_part for a in result)
            if not existing:
                try:
                    mirrored_uv = uv_for(mirrored_part)
                    mirrored_assignment = Assignment(
                        id=f"{assignment.id}_mirror",
                        part=mirrored_part,
                        uv_region=mirrored_uv,
                        ops=assignment.ops.copy(),
                        z_index=assignment.z_index,
                        symmetry={"mirrored_from": assignment.part},
                        notes=f"Mirrored from {assignment.part}"
                    )
                    result.append(mirrored_assignment)
                    mirrored_count += 1
                except KeyError:
                    logger.warning(f"Could not mirror {assignment.part} - no UV data for {mirrored_part}")
    
    if mirrored_count > 0:
        logger.info(f"Applied symmetry: mirrored {mirrored_count} assignments")
        
    return result


def _apply_immersion_effects(assignments: List[Assignment], style_spec: Dict[str, Any]) -> List[Assignment]:
    """Apply immersion and depth effects based on wow_knobs."""
    wow_knobs = style_spec.get("wow_knobs", {})
    overlay_complexity = wow_knobs.get("overlay_complexity", 0.0)
    
    if overlay_complexity < 0.6:
        return assignments
        
    result = assignments.copy()
    auto_added = []
    
    # Find base garment assignments that could use overlay enhancement
    for assignment in assignments:
        if ".base." in assignment.part and any(op.op in ["gradient", "fabric"] for op in assignment.ops):
            # Try to add overlay enhancement
            overlay_part = assignment.part.replace(".base.", ".overlay.")
            
            # Check if overlay already exists
            if any(a.part == overlay_part for a in result):
                continue
                
            try:
                overlay_uv = uv_for(overlay_part)
                
                # Create enhancement ops
                enhancement_ops = [
                    PaintOp("edge_highlight", {"intensity": "auto"}),
                    PaintOp("bevel", {"strength": "auto"})
                ]
                
                enhanced_assignment = Assignment(
                    id=f"auto_enhance_{uuid.uuid4().hex[:8]}",
                    part=overlay_part,
                    uv_region=overlay_uv,
                    ops=enhancement_ops,
                    z_index=assignment.z_index + 10,
                    notes="Auto-added immersion enhancement"
                )
                
                result.append(enhanced_assignment)
                auto_added.append(overlay_part)
                
            except KeyError:
                logger.debug(f"Could not enhance {assignment.part} - no overlay UV data")
    
    if auto_added:
        logger.info(f"Applied immersion effects to {len(auto_added)} parts: {auto_added}")
        
    return result


def _assign_z_indices(assignments: List[Assignment]) -> List[Assignment]:
    """Assign appropriate z-index values to assignments."""
    for assignment in assignments:
        if assignment.z_index != 0:
            continue  # Already set
            
        # Base layer = 0, overlay = 10
        if ".base." in assignment.part:
            assignment.z_index = 0
        elif ".overlay." in assignment.part:
            assignment.z_index = 10
            
        # Specific operation adjustments
        for op in assignment.ops:
            if op.op in ["edge_highlight", "bevel"]:
                assignment.z_index += 5
            elif op.op in ["visor", "crest"]:
                assignment.z_index += 3
                
    return assignments


def build_paint_plan(
    style_spec: Dict[str, Any], 
    seed: Optional[int] = None, 
    use_llm: bool = True
) -> PaintPlan:
    """
    Build a complete PaintPlan from StyleSpec.
    
    Args:
        style_spec: Style specification from Step 2
        seed: Random seed for reproducibility
        use_llm: Whether to use LLM for semantic planning
        
    Returns:
        Complete PaintPlan with UV coordinates and assignments
    """
    if seed is None:
        import random
        seed = random.randint(0, 999999)
        
    logger.info(f"Building paint plan with seed {seed}, LLM={use_llm}")
    
    debug_info = {
        "archetype": _extract_archetype_name(style_spec),
        "seed": seed,
        "use_llm": use_llm,
        "collisions_resolved": [],
        "auto_added": [],
        "corrections": []
    }
    
    # Step a: Get semantic assignments
    semantic_assignments = propose_assignments(style_spec, use_llm)
    logger.info(f"Generated {len(semantic_assignments)} semantic assignments")
    
    # Step b & c: Convert to Assignment objects with UV coordinates
    assignments = []
    for i, semantic in enumerate(semantic_assignments):
        try:
            # Auto-correct layer if needed
            part = semantic["part"]
            ops_data = semantic.get("ops", [])
            corrected_part = _auto_correct_layer(part, ops_data)
            
            if corrected_part != part:
                debug_info["corrections"].append(f"{part} -> {corrected_part}")
            
            # Normalize and get UV coordinates
            normalized_part = normalize_part_id(corrected_part)
            uv_region = uv_for(normalized_part)
            
            # Convert ops to PaintOp objects
            ops = []
            for op_data in ops_data:
                if isinstance(op_data, list) and len(op_data) >= 1:
                    op_name = op_data[0]
                    op_params = op_data[1] if len(op_data) > 1 else {}
                    if not isinstance(op_params, dict):
                        # Handle legacy format
                        op_params = {"style": op_params}
                    ops.append(PaintOp(op_name, op_params))
            
            assignment = Assignment(
                id=f"assign_{i:03d}",
                part=normalized_part,
                uv_region=uv_region,
                ops=ops,
                notes=f"From semantic assignment {i}"
            )
            assignments.append(assignment)
            
        except Exception as e:
            logger.error(f"Failed to process semantic assignment {i}: {e}")
            continue
    
    # Step d: Apply symmetry
    mirror_limbs = True  # Default config
    assignments = _apply_symmetry(assignments, mirror_limbs)
    
    # Step e: Resolve collisions
    assignments = _resolve_collisions(assignments)
    
    # Step f: Apply immersion effects
    assignments = _apply_immersion_effects(assignments, style_spec)
    
    # Step g: Set constraints
    model = style_spec.get("model", "steve")
    constraints = {
        "java_base_opaque": True
    }
    
    if model == "alex":
        debug_info["thin_arms"] = True
    
    # Step h & i: Assign z-indices and sort
    assignments = _assign_z_indices(assignments)
    
    # Validate UV regions
    for assignment in assignments:
        if not validate_uv_region(assignment.uv_region):
            logger.error(f"Invalid UV region for {assignment.part}: {assignment.uv_region}")
    
    # Create final paint plan
    paint_plan = PaintPlan(
        version="2.0",
        model=model,
        constraints=constraints,
        assignments=assignments,
        debug=debug_info,
        seed=seed
    )
    
    # Sort by z-index
    paint_plan.sort_by_z_index()
    
    logger.info(f"Built paint plan with {len(assignments)} assignments")
    return paint_plan


def generate_paint_plan(
    style_spec: Dict[str, Any], 
    seed: Optional[int] = None, 
    use_llm: bool = True
) -> Dict[str, Any]:
    """
    Generate a paint plan as dictionary (convenience wrapper).
    
    Args:
        style_spec: Style specification from Step 2
        seed: Random seed for reproducibility
        use_llm: Whether to use LLM for semantic planning
        
    Returns:
        Paint plan as JSON-friendly dictionary
    """
    paint_plan = build_paint_plan(style_spec, seed, use_llm)
    return paint_plan.to_dict()
