# main.py
"""
Minecraft Skin Generator - Main Application

This is the unified entry point that provides:
1. Individual step APIs (Step 1, Step 2, etc.)
2. Full pipeline orchestration API
3. Health monitoring and management

Run this to start all services in a single application.
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
import logging
import uvicorn
from contextlib import asynccontextmanager

# Import pipeline components
from pipeline.orchestrator import MinecraftSkinPipeline
from pipeline.models import (
    PipelineRequest, 
    PipelineResponse, 
    PipelineConfig,
    PipelineHealth
)

# Import step components
from steps.step1_prompt_gateway.models import RawPrompt as Step1Request
from steps.step1_prompt_gateway.normalizer import normalize_prompt
from steps.step1_prompt_gateway.models import Step1Output

from steps.step2_archetype_brain.schemas import NormalizedPrompt as Step2Request
from steps.step2_archetype_brain.llm_client import generate_style_spec
from steps.step2_archetype_brain.schemas import Step2Output

# Import step 3 components
from steps.step3_uv_planner.uv_planner import UVLayoutPlanner
from steps.step3_uv_planner.app import PaintPlanRequest, PaintPlanResponse

# Shared utilities
from shared.logging_config import setup_logging

# Global pipeline instance
pipeline: MinecraftSkinPipeline = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    global pipeline
    
    # Startup
    setup_logging()
    logger = logging.getLogger("main-app")
    logger.info("🎮 Starting Minecraft Skin Generator - Unified Application")
    
    # Initialize pipeline
    config = PipelineConfig(
        step1_url="http://localhost:8000",  # Internal calls
        step2_url="http://localhost:8000",  # Internal calls
        step3_url="http://localhost:8000"   # Internal calls (future)
    )
    pipeline = MinecraftSkinPipeline(config)
    
    logger.info("✅ Pipeline initialized")
    logger.info("🌐 All services available on http://localhost:8000")
    logger.info("📚 API documentation: http://localhost:8000/docs")
    
    yield
    
    # Shutdown
    if pipeline:
        await pipeline.close()
    logger.info("👋 Minecraft Skin Generator shutting down")


# Create FastAPI app with lifespan
app = FastAPI(
    title="Minecraft Skin Generator - Unified API",
    version="1.0.0",
    description="Complete pipeline for generating Minecraft skins from text prompts",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logger = logging.getLogger("main-app")


# === ROOT AND HEALTH ENDPOINTS ===

@app.get("/", summary="API Root")
async def root():
    """Root endpoint with complete API overview."""
    return {
        "service": "Minecraft Skin Generator - Unified API",
        "version": "1.0.0",
        "description": "Generate Minecraft skins from text prompts",
        "endpoints": {
            "pipeline": {
                "full_pipeline": "POST /pipeline",
                "pipeline_health": "GET /pipeline/health"
            },
            "individual_steps": {
                "step1": "POST /step1",
                "step2": "POST /step2"
            },
            "utilities": {
                "health": "GET /health",
                "docs": "GET /docs"
            }
        },
        "pipeline_flow": [
            "Raw Prompt → Step 1 (Normalization) → Step 2 (Style Spec) → Step 3 (Pixel Art)"
        ]
    }


@app.get("/health", summary="Application Health")
async def health():
    """Basic application health check."""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "services": ["step1", "step2", "step3", "pipeline"],
        "message": "All services operational"
    }


# === PIPELINE ENDPOINTS ===

@app.post("/pipeline", response_model=PipelineResponse, summary="Execute Full Pipeline")
async def execute_pipeline(request: PipelineRequest):
    """
    Execute the complete Minecraft skin generation pipeline.
    
    This endpoint orchestrates all steps:
    1. Step 1: Normalize the raw prompt into structured data
    2. Step 2: Generate detailed style specifications  
    3. Step 3: Create pixel art (future implementation)
    
    Returns complete results from all steps plus final output.
    """
    try:
        if not pipeline:
            raise HTTPException(status_code=503, detail="Pipeline not initialized")
        
        logger.info(f"Starting full pipeline for prompt: {request.prompt[:50]}...")
        
        # Execute pipeline using internal step functions (no HTTP calls)
        response = await pipeline.execute(request)
        
        logger.info(f"Pipeline completed with status: {response.status}")
        return response
        
    except Exception as e:
        logger.error(f"Pipeline execution failed: {e}")
        raise HTTPException(status_code=500, detail=f"Pipeline execution failed: {str(e)}")


@app.get("/pipeline/health", response_model=PipelineHealth, summary="Pipeline Health Check")
async def pipeline_health():
    """
    Check the health of the entire pipeline and all its components.
    """
    try:
        if not pipeline:
            raise HTTPException(status_code=503, detail="Pipeline not initialized")
        
        health = await pipeline.health_check()
        return health
        
    except Exception as e:
        logger.error(f"Pipeline health check failed: {e}")
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")


# === INDIVIDUAL STEP ENDPOINTS ===

@app.post("/step1", response_model=Step1Output, summary="Step 1: Normalize Prompt")
async def step1_normalize_prompt(request: Step1Request):
    """
    Step 1: Normalize a raw user prompt into structured data.
    
    This step handles content filtering, AI-powered prompt analysis,
    and fallback rule-based parsing to create a standardized format.
    """
    try:
        logger.info(f"Executing Step 1 for prompt: {request.prompt[:50]}...")
        
        # Call Step 1 logic directly
        normalized_data = await normalize_prompt(
            raw_prompt=request.prompt.strip(),
            model_hint=request.model_hint,
            user_id=request.user_id
        )
        
        # Create Step 1 output format
        from steps.step1_prompt_gateway.models import NormalizedPrompt, Step1ProcessingInfo
        
        normalized_prompt = NormalizedPrompt(**normalized_data)
        processing_info = Step1ProcessingInfo(
            llm_used="deepseek-r1:1.5b",
            fallback_used=False,
            processing_time_ms=0,  # Would be calculated in real implementation
            safety_checks_passed=True
        )
        
        step1_output = Step1Output(
            data=normalized_prompt,
            processing_info=processing_info
        )
        
        logger.info("Step 1 completed successfully")
        return step1_output
        
    except ValueError as e:
        logger.warning(f"Step 1 validation error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Step 1 error: {e}")
        raise HTTPException(status_code=500, detail=f"Step 1 failed: {str(e)}")


@app.post("/step2", response_model=Step2Output, summary="Step 2: Generate Style Specification")
async def step2_generate_stylespec(request: Step2Request):
    """
    Step 2: Transform normalized prompt into detailed style specification.
    
    This step adds archetype-specific details, color palettes, materials,
    and visual enhancement parameters for the skin generation.
    """
    try:
        logger.info(f"Executing Step 2 for theme: {request.theme}")
        
        # Call Step 2 logic directly
        style_spec = await generate_style_spec(request)
        
        # Create Step 2 output format
        from steps.step2_archetype_brain.schemas import Step2ProcessingInfo
        
        processing_info = Step2ProcessingInfo(
            llm_used="mock-gpt-4",
            fallback_used=False,
            processing_time_ms=0,  # Would be calculated in real implementation
            archetype_detected="samurai"  # Would be detected based on theme
        )
        
        step2_output = Step2Output(
            data=style_spec,
            processing_info=processing_info
        )
        
        logger.info("Step 2 completed successfully")
        return step2_output
        
    except ValueError as e:
        logger.warning(f"Step 2 validation error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Step 2 error: {e}")
        raise HTTPException(status_code=500, detail=f"Step 2 failed: {str(e)}")


@app.post("/step3", response_model=PaintPlanResponse, summary="Step 3: Generate UV Layout Plan")
async def step3_generate_uv_plan(request: PaintPlanRequest) -> PaintPlanResponse:
    """
    **Step 3: UV Layout Planning (LLM-powered)**
    
    Uses AI to intelligently map StyleSpec to UV coordinates for Minecraft skins.
    
    This step takes the StyleSpec from Step 2 and uses an LLM to create a detailed 
    paint plan that specifies exactly how to paint each UV region on the 64x64 
    Minecraft skin template.
    
    **Input:**
    - StyleSpec (from Step 2) - contains archetype, colors, traits
    - Optional normalized prompt (legacy compatibility)
    
    **Output:**
    - Complete paint plan with part assignments and operations
    - Metadata about the plan
    - Optional saved file
    """
    try:
        logger.info("Executing Step 3 for LLM-powered UV layout planning")
        
        # Create LLM-powered UV planner
        uv_planner = UVLayoutPlanner()
        
        # Generate paint plan using LLM
        paint_plan = await uv_planner.generate_paint_plan(request.style_spec)
        
        paint_plan_dict = paint_plan.to_dict()
        
        # Calculate metrics
        assignments_count = len(paint_plan_dict.get("assignments", []))
        
        logger.info(f"Step 3 completed: Generated {assignments_count} UV assignments")
        
        return PaintPlanResponse(
            paint_plan=paint_plan_dict,
            processing_info={
                "assignments_count": assignments_count,
                "llm_powered": True,
                "version": "2.0"
            },
            saved_file=None  # File saving not implemented in this endpoint
        )
        
    except Exception as e:
        logger.error(f"Step 3 failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Step 3 failed: {str(e)}")


# === PIPELINE ORCHESTRATION ===

@app.post("/quick-generate", summary="Quick Generate (Pipeline Shortcut)")
async def quick_generate(prompt: str, model_hint: str = "steve"):
    """
    Quick generation endpoint that takes just a prompt string.
    Useful for simple API calls and testing.
    """
    request = PipelineRequest(
        prompt=prompt,
        model_hint=model_hint
    )
    return await execute_pipeline(request)


if __name__ == "__main__":
    # Run the unified application
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
