# steps/step3_uv_planner/app.py
"""
Step 3: UV Layout Planner v2 FastAPI Application

Provides a FastAPI service for generating coordinate-accurate UV layout plans
for Minecraft skins using the new PaintPlan v2 architecture.
"""

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
import logging
from typing import Dict, Any, Optional
import json
import os
from pathlib import Path

from .planner import generate_paint_plan

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("step3-uv-planner-v2")

app = FastAPI(
    title="Step 3: UV Layout Planner v2",
    description="Coordinate-accurate AI-powered UV layout planning with PaintPlan v2",
    version="2.0.0"
)

class PaintPlanRequest(BaseModel):
    """Request model for paint plan generation."""
    style_spec: Dict[str, Any] = Field(..., description="StyleSpec from Step 2")
    seed: Optional[int] = Field(None, description="Random seed for reproducible results")
    use_llm: bool = Field(True, description="Use LLM for semantic planning")
    save_file: Optional[bool] = Field(True, description="Save paint plan to file")

class PaintPlanResponse(BaseModel):
    """Response model for paint plan generation."""
    paint_plan: Dict[str, Any] = Field(..., description="Generated PaintPlan v2 with UV coordinates")
    processing_info: Dict[str, Any] = Field(..., description="Processing metadata")
    saved_file: Optional[str] = Field(None, description="Path where plan was saved")

@app.post("/generate", response_model=PaintPlanResponse)
async def generate_paint_plan_endpoint(
    request: PaintPlanRequest,
    use_llm: bool = Query(None, description="Override LLM usage"),
    seed: Optional[int] = Query(None, description="Override random seed")
):
    """
    Generate coordinate-accurate paint plan from StyleSpec.
    
    Uses the new PaintPlan v2 architecture with:
    - Precise UV coordinate mapping
    - LLM-powered semantic assignment generation
    - Collision resolution and layer planning
    - Automatic symmetry handling
    - Immersion effects and depth enhancement
    """
    try:
        # Use query parameters if provided, otherwise use request values
        effective_use_llm = use_llm if use_llm is not None else request.use_llm
        effective_seed = seed if seed is not None else request.seed
        
        logger.info(f"Generating PaintPlan v2 with LLM={effective_use_llm}, seed={effective_seed}")
        
        # Generate paint plan using new v2 planner
        paint_plan_dict = generate_paint_plan(
            style_spec=request.style_spec,
            seed=effective_seed,
            use_llm=effective_use_llm
        )
        
        # Save to output directory if requested
        saved_file = None
        if request.save_file:
            try:
                output_dir = Path("out/paint_plans")
                output_dir.mkdir(parents=True, exist_ok=True)
                
                plan_seed = paint_plan_dict.get("seed", effective_seed or 0)
                output_file = output_dir / f"paint_plan_v2_{plan_seed}.json"
                
                with open(output_file, 'w') as f:
                    json.dump(paint_plan_dict, f, indent=2)
                    
                saved_file = str(output_file)
                logger.info(f"Saved PaintPlan v2 to {output_file}")
            except Exception as save_error:
                logger.warning(f"Failed to save paint plan: {save_error}")
        
        processing_info = {
            "version": "2.0",
            "llm_used": effective_use_llm and os.getenv("USE_STEP3_LLM", "True").lower() == "true",
            "seed": paint_plan_dict.get("seed", 0),
            "assignments_count": len(paint_plan_dict.get("assignments", [])),
            "uv_template": "minecraft_64x64",
            "has_coordinates": True,
            "features_enabled": [
                "coordinate_mapping",
                "collision_resolution", 
                "symmetry_handling",
                "immersion_effects",
                "layer_planning"
            ]
        }
        
        return PaintPlanResponse(
            paint_plan=paint_plan_dict,
            processing_info=processing_info,
            saved_file=saved_file
        )
        
    except Exception as e:
        logger.error(f"PaintPlan v2 generation failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"PaintPlan v2 generation failed: {str(e)}"
        )

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy", 
        "service": "step3-uv-planner-v2", 
        "version": "2.0.0",
        "architecture": "paintplan_v2",
        "coordinate_accurate": True
    }

@app.get("/capabilities")
async def get_capabilities():
    """Get UV planner v2 capabilities and features."""
    return {
        "version": "2.0",
        "paint_operations": [
            "solid", "gradient", "pattern", "eye_slot", "crest", "stripe", "accent"
        ],
        "uv_parts": [
            "head.base.front", "head.base.back", "head.base.right", "head.base.left", "head.base.top", "head.base.bottom",
            "head.overlay.front", "head.overlay.back", "head.overlay.right", "head.overlay.left", "head.overlay.top", "head.overlay.bottom",
            "body.base.front", "body.base.back", "body.base.right", "body.base.left", "body.base.top", "body.base.bottom",
            "body.overlay.front", "body.overlay.back", "body.overlay.right", "body.overlay.left", "body.overlay.top", "body.overlay.bottom",
            "arm_right.base.front", "arm_right.base.back", "arm_right.base.right", "arm_right.base.left", "arm_right.base.top", "arm_right.base.bottom",
            "arm_right.overlay.front", "arm_right.overlay.back", "arm_right.overlay.right", "arm_right.overlay.left", "arm_right.overlay.top", "arm_right.overlay.bottom",
            "arm_left.base.front", "arm_left.base.back", "arm_left.base.right", "arm_left.base.left", "arm_left.base.top", "arm_left.base.bottom",
            "arm_left.overlay.front", "arm_left.overlay.back", "arm_left.overlay.right", "arm_left.overlay.left", "arm_left.overlay.top", "arm_left.overlay.bottom",
            "leg_right.base.front", "leg_right.base.back", "leg_right.base.right", "leg_right.base.left", "leg_right.base.top", "leg_right.base.bottom",
            "leg_right.overlay.front", "leg_right.overlay.back", "leg_right.overlay.right", "leg_right.overlay.left", "leg_right.overlay.top", "leg_right.overlay.bottom",
            "leg_left.base.front", "leg_left.base.back", "leg_left.base.right", "leg_left.base.left", "leg_left.base.top", "leg_left.base.bottom",
            "leg_left.overlay.front", "leg_left.overlay.back", "leg_left.overlay.right", "leg_left.overlay.left", "leg_left.overlay.top", "leg_left.overlay.bottom"
        ],
        "features": [
            "Coordinate-accurate UV mapping",
            "LLM-powered semantic assignment",
            "Collision detection and resolution", 
            "Automatic symmetry handling",
            "Immersion effects and depth",
            "Layer planning with z-indexing",
            "Fallback mode for reliability"
        ],
        "template_size": "64x64",
        "layers": ["base", "overlay"],
        "coordinate_system": "minecraft_standard",
        "data_contracts": ["PaintOp", "Assignment", "PaintPlan"]
    }

@app.get("/")
async def root():
    """Root endpoint with service information."""
    return {
        "service": "Step 3: UV Layout Planner v2",
        "version": "2.0.0",
        "description": "Coordinate-accurate AI-powered UV layout planning for Minecraft skins",
        "architecture": "paintplan_v2",
        "features": [
            "Precise UV coordinate mapping",
            "LLM-powered semantic assignment generation",
            "Collision resolution and layer planning", 
            "Automatic symmetry handling",
            "Immersion effects and depth enhancement"
        ],
        "endpoints": {
            "POST /generate": "Generate coordinate-accurate paint plan from StyleSpec",
            "GET /health": "Health check",
            "GET /capabilities": "Service capabilities and features"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
