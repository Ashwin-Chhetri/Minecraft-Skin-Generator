# pipeline/models.py
"""
Pipeline Data Models

Common data models used across the entire pipeline.
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime


class PipelineRequest(BaseModel):
    """
    Request to the full pipeline starting from a raw prompt.
    """
    prompt: str = Field(..., min_length=1, max_length=1000, description="User's raw prompt")
    model_hint: Optional[str] = Field("steve", description="Minecraft model preference (steve/alex)")
    user_id: Optional[str] = Field(None, description="Optional user identifier")
    config: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Pipeline configuration")

    class Config:
        json_schema_extra = {
            "example": {
                "prompt": "cute fox with blue jacket and katana",
                "model_hint": "steve",
                "user_id": "user123",
                "config": {"use_enhanced_processing": True}
            }
        }


class StepResult(BaseModel):
    """
    Result from an individual pipeline step.
    """
    step: str = Field(..., description="Step identifier")
    version: str = Field(..., description="Step version")
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    data: Dict[str, Any] = Field(..., description="Step output data")
    processing_info: Dict[str, Any] = Field(default_factory=dict, description="Processing metadata")


class PipelineResponse(BaseModel):
    """
    Complete pipeline response with results from all steps.
    """
    pipeline_id: str = Field(..., description="Unique pipeline execution ID")
    status: str = Field(..., description="Pipeline status (success, failed, partial)")
    total_processing_time_ms: int = Field(..., description="Total processing time")
    
    # Results from each step
    step1_result: Optional[StepResult] = Field(None, description="Step 1: Prompt normalization")
    step2_result: Optional[StepResult] = Field(None, description="Step 2: Style specification") 
    step3_result: Optional[StepResult] = Field(None, description="Step 3: Pixel art generation")
    
    # Final output
    final_output: Optional[Dict[str, Any]] = Field(None, description="Final pipeline output")
    
    # Error information
    error: Optional[str] = Field(None, description="Error message if pipeline failed")
    failed_step: Optional[str] = Field(None, description="Step where pipeline failed")

    class Config:
        json_schema_extra = {
            "example": {
                "pipeline_id": "pipe_abc123",
                "status": "success",
                "total_processing_time_ms": 5200,
                "step1_result": {
                    "step": "prompt_normalization",
                    "version": "1.0",
                    "data": {"theme": "cute fox warrior"},
                    "processing_info": {"processing_time_ms": 1500}
                },
                "step2_result": {
                    "step": "archetype_brain", 
                    "version": "1.0",
                    "data": {"model": "steve", "palette": {}},
                    "processing_info": {"processing_time_ms": 2800}
                },
                "final_output": {"skin_data": "base64_encoded_skin"}
            }
        }


class PipelineConfig(BaseModel):
    """
    Configuration for pipeline execution.
    """
    # Service URLs
    step1_url: str = Field("http://localhost:8001", description="Step 1 service URL")
    step2_url: str = Field("http://localhost:8002", description="Step 2 service URL") 
    step3_url: str = Field("http://localhost:8003", description="Step 3 service URL")
    
    # Timeouts
    step_timeout_seconds: int = Field(30, description="Timeout for each step")
    total_timeout_seconds: int = Field(120, description="Total pipeline timeout")
    
    # Retry settings
    max_retries: int = Field(2, description="Maximum retries per step")
    retry_delay_seconds: float = Field(1.0, description="Delay between retries")
    
    # Features
    enable_step1: bool = Field(True, description="Enable step 1")
    enable_step2: bool = Field(True, description="Enable step 2")
    enable_step3: bool = Field(True, description="Enable step 3 (UV Layout Planner)")
    
    # Validation
    validate_intermediate_results: bool = Field(True, description="Validate results between steps")


class PipelineHealth(BaseModel):
    """
    Health status of the entire pipeline.
    """
    status: str = Field(..., description="Overall pipeline health")
    steps_status: Dict[str, str] = Field(..., description="Health status of each step")
    total_uptime_seconds: float = Field(..., description="Pipeline uptime")
    last_successful_execution: Optional[str] = Field(None, description="Last successful pipeline execution")
    error_rate: float = Field(0.0, description="Recent error rate (0.0-1.0)")

    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "steps_status": {
                    "step1": "healthy",
                    "step2": "healthy", 
                    "step3": "not_implemented"
                },
                "total_uptime_seconds": 3600.0,
                "last_successful_execution": "2025-08-19T12:34:56.789Z",
                "error_rate": 0.02
            }
        }
