# step2_archetype_brain/main.py
"""
FastAPI application for Step 2: Archetype & Reference Brain

This service transforms normalized prompts from Step 1 into detailed StyleSpec
JSON specifications for Minecraft skin generation.
"""

from fastapi import FastAPI, HTTPException
import logging
import time
from datetime import datetime

from .schemas import (
    NormalizedPrompt,
    StyleSpec, 
    Step2Output,
    Step2ProcessingInfo,
    StyleSpecError,
    HealthResponse
)
from .llm_client import generate_style_spec

app = FastAPI(
    title="Minecraft Skin Generator - Archetype & Reference Brain",
    version="1.0",
    description="Step 2: Transform normalized prompts into detailed style specifications"
)

# --- Logging setup ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("step2-archetype-brain")

# Track startup time for health endpoint
startup_time = time.time()


@app.get("/", summary="API Root")
async def root():
    """Root endpoint with basic API information."""
    return {
        "service": "Minecraft Skin Generator - Archetype & Reference Brain",
        "step": 2,
        "description": "Transforms normalized prompts into detailed style specifications",
        "version": "1.0",
        "endpoints": {
            "step2": "/step2",
            "stylespec": "/stylespec", 
            "health": "/health",
            "docs": "/docs"
        }
    }


@app.get("/health", response_model=HealthResponse, summary="Health Check")
async def health_check():
    """Health check endpoint that returns service status and basic metrics."""
    uptime = time.time() - startup_time
    
    # Check LLM status
    llm_status = "available"
    try:
        # Could add a simple LLM test here
        pass
    except Exception:
        llm_status = "degraded"
    
    return HealthResponse(
        status="healthy",
        version="1.0",
        llm_status=llm_status,
        uptime=uptime
    )


@app.post("/step2", response_model=Step2Output,
          responses={
              400: {"model": StyleSpecError},
              500: {"model": StyleSpecError}
          },
          summary="Step 2: Generate Style Specification")
async def step2_generate_stylespec(normalized_prompt: NormalizedPrompt):
    """
    Step 2 of the Minecraft Skin Generator pipeline: Archetype & Reference Brain.
    
    This endpoint takes a normalized prompt from Step 1 and generates a comprehensive
    StyleSpec that includes:
    - Color palettes with hex color specifications
    - Material ramps with shadow/highlight gradients
    - Archetype-specific accessories and details
    - Facial expression mappings
    - Visual enhancement parameters
    
    Args:
        normalized_prompt: Normalized prompt data from Step 1
        
    Returns:
        Step2Output with StyleSpec data and processing metadata
        
    Raises:
        HTTPException: If style spec generation fails
    """
    start_time = time.time()
    
    try:
        logger.info(f"Processing Step 2 for theme: {normalized_prompt.theme}")
        
        # Generate style specification
        style_spec = await generate_style_spec(normalized_prompt)
        
        # Create processing info
        processing_time = int((time.time() - start_time) * 1000)
        
        # Detect archetype from theme
        theme_lower = normalized_prompt.theme.lower()
        archetype_detected = "generic"
        
        archetype_keywords = {
            "samurai": ["samurai", "japanese", "warrior", "katana"],
            "cyberpunk": ["cyber", "tech", "neon", "robot", "digital"],
            "pirate": ["pirate", "sea", "ship", "captain", "nautical"],
            "animal": ["fox", "wolf", "cat", "animal", "furry"],
            "knight": ["knight", "armor", "medieval", "crusader"],
            "wizard": ["wizard", "mage", "magic", "sorcerer"]
        }
        
        for archetype, keywords in archetype_keywords.items():
            if any(keyword in theme_lower for keyword in keywords):
                archetype_detected = archetype
                break
        
        processing_info = Step2ProcessingInfo(
            llm_used="mock-gpt-4",  # This would be dynamic based on actual client used
            fallback_used=False,
            processing_time_ms=processing_time,
            archetype_detected=archetype_detected
        )
        
        # Create pipeline output
        pipeline_output = Step2Output(
            data=style_spec,
            processing_info=processing_info
        )
        
        logger.info(f"Step 2 completed in {processing_time}ms for archetype: {archetype_detected}")
        return pipeline_output
        
    except ValueError as e:
        logger.warning(f"Step 2 validation error: {e}")
        error = StyleSpecError(
            error_type="validation_error",
            message="Failed to generate valid style specification",
            details=str(e)
        )
        raise HTTPException(status_code=400, detail=error.dict())
    
    except Exception as e:
        logger.error(f"Step 2 unexpected error: {e}")
        error = StyleSpecError(
            error_type="generation_error",
            message="Internal error during style specification generation",
            details=str(e)
        )
        raise HTTPException(status_code=500, detail=error.dict())


@app.post("/stylespec", response_model=StyleSpec,
          responses={
              400: {"model": StyleSpecError},
              500: {"model": StyleSpecError}
          },
          summary="Generate Style Specification (Direct)")
async def generate_stylespec_direct(normalized_prompt: NormalizedPrompt):
    """
    Direct endpoint to generate a StyleSpec without pipeline metadata.
    
    This is a simpler interface that returns just the StyleSpec data,
    useful for testing or when pipeline metadata is not needed.
    
    Args:
        normalized_prompt: Normalized prompt data from Step 1
        
    Returns:
        StyleSpec with complete style information
        
    Raises:
        HTTPException: If style spec generation fails
    """
    start_time = time.time()
    
    try:
        logger.info(f"Direct StyleSpec generation for theme: {normalized_prompt.theme}")
        
        # Generate style specification
        style_spec = await generate_style_spec(normalized_prompt)
        
        processing_time = int((time.time() - start_time) * 1000)
        logger.info(f"Direct StyleSpec generated in {processing_time}ms")
        
        return style_spec
        
    except ValueError as e:
        logger.warning(f"StyleSpec validation error: {e}")
        error = StyleSpecError(
            error_type="validation_error",
            message="Failed to generate valid style specification",
            details=str(e)
        )
        raise HTTPException(status_code=400, detail=error.dict())
    
    except Exception as e:
        logger.error(f"StyleSpec generation error: {e}")
        error = StyleSpecError(
            error_type="generation_error",
            message="Internal error during style specification generation",
            details=str(e)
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


# Startup and shutdown events
@app.on_event("startup")
async def startup_event():
    """Startup event handler."""
    logger.info("🎨 Minecraft Skin Generator - Archetype & Reference Brain starting up...")
    logger.info("🧠 Step 2: Style Specification Generation Service")
    logger.info("🔗 API documentation available at /docs")
    logger.info("💚 Health check available at /health")
    logger.info("🚀 Main endpoint available at /step2")
    logger.info("🎯 Direct endpoint available at /stylespec")


@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown event handler."""
    logger.info("🎨 Minecraft Skin Generator - Archetype & Reference Brain shutting down...")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
