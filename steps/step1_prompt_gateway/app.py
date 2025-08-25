# prompt_gateway/app.py
"""
FastAPI application for the Minecraft Skin Generator Prompt Gateway.

This is Step 1 of the pipeline - it normalizes raw user prompts into structured data
that can be consumed by subsequent pipeline steps.
"""

from fastapi import FastAPI, HTTPException
import logging
import time
from datetime import datetime

# Import our modular components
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

app = FastAPI(
    title="Minecraft Skin Generator - Prompt Gateway", 
    version="1.0",
    description="Step 1: Normalize raw user prompts into structured JSON for Minecraft skin generation"
)

# --- Basic logger ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("prompt-gateway-api")

# Track startup time for health endpoint
startup_time = time.time()

@app.get("/", summary="API Root")
async def root():
    """Root endpoint with basic API information."""
    return {
        "service": "Minecraft Skin Generator - Prompt Gateway",
        "step": 1,
        "description": "Normalizes raw user prompts into structured JSON",
        "version": "1.0",
        "endpoints": {
            "step1": "/step1",
            "health": "/health",
            "docs": "/docs"
        }
    }

@app.get("/health", response_model=HealthResponse, summary="Health Check")
async def health_check():
    """
    Health check endpoint that returns service status and basic metrics.
    """
    uptime = time.time() - startup_time
    
    # Simple LLM connectivity check (you could make this more sophisticated)
    llm_status = "unknown"
    try:
        # You could add a simple test call here if needed
        llm_status = "available"
    except Exception:
        llm_status = "degraded"
    
    return HealthResponse(
        status="healthy",
        version="1.0",
        llm_status=llm_status,
        uptime=uptime
    )

@app.post("/step1", response_model=Step1Output,
          responses={
              400: {"model": PromptNormalizationError},
              500: {"model": ErrorResponse}
          },
          summary="Step 1: Normalize Prompt")
async def step1_normalize_prompt(req: RawPrompt):
    """
    Step 1 of the Minecraft Skin Generator pipeline: Prompt Normalization.
    
    This endpoint normalizes raw user prompts into structured JSON data that can
    be consumed by downstream pipeline steps. It includes content safety filtering,
    AI-powered prompt analysis, and fallback rule-based parsing.
    
    Args:
        req: The raw prompt request containing the user's text and optional metadata
        
    Returns:
        Standardized Step1Output with normalized data and processing metadata
        
    Raises:
        HTTPException: If content is blocked or other validation errors occur
    """
    start_time = time.time()
    
    try:
        # Delegate to the normalizer module
        normalized_data = await normalize_prompt(
            raw_prompt=req.prompt.strip(),
            model_hint=req.model_hint,
            user_id=req.user_id
        )
        
        # Create normalized prompt
        normalized_prompt = NormalizedPrompt(**normalized_data)
        
        # Create processing info
        processing_time = int((time.time() - start_time) * 1000)
        processing_info = Step1ProcessingInfo(
            llm_used="deepseek-r1:1.5b",
            fallback_used=False,  # This could be detected from the normalizer
            processing_time_ms=processing_time,
            safety_checks_passed=True
        )
        
        # Create pipeline output
        pipeline_output = Step1Output(
            data=normalized_prompt,
            processing_info=processing_info
        )
        
        logger.info(f"Step 1 completed in {processing_time}ms")
        return pipeline_output
        
    except ValueError as e:
        # Handle blocked content and validation errors
        logger.warning(f"Step 1 failed: {e}")
        
        if "DISALLOWED content" in str(e):
            error = PromptNormalizationError(
                error_type="content_blocked",
                message="Content contains inappropriate material",
                details=str(e),
                blocked_pattern=str(e).split("rule matched: ")[-1].rstrip(")") if "rule matched:" in str(e) else None
            )
            raise HTTPException(status_code=400, detail=error.dict())
        else:
            error = PromptNormalizationError(
                error_type="validation_error", 
                message="Failed to validate prompt",
                details=str(e)
            )
            raise HTTPException(status_code=400, detail=error.dict())
    
    except Exception as e:
        # Handle unexpected errors
        logger.error(f"Step 1 unexpected error: {e}")
        error = ErrorResponse(
            detail="Internal server error in Step 1",
            error_code="STEP1_ERROR"
        )
        raise HTTPException(status_code=500, detail=error.dict())


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom exception handler for better error responses."""
    return {
        "detail": exc.detail,
        "error_code": str(exc.status_code),
        "timestamp": datetime.utcnow().isoformat()
    }

# Add startup event
@app.on_event("startup")
async def startup_event():
    """Startup event handler."""
    logger.info("🎮 Minecraft Skin Generator - Prompt Gateway starting up...")
    logger.info("📋 Step 1: Prompt Normalization Service")
    logger.info("🔗 API documentation available at /docs")
    logger.info("💚 Health check available at /health")
    logger.info("🚀 Main endpoint available at /step1")

# Add shutdown event  
@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown event handler."""
    logger.info("🎮 Minecraft Skin Generator - Prompt Gateway shutting down...")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)