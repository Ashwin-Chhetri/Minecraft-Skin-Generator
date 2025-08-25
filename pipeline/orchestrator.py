# pipeline/orchestrator.py
"""
Pipeline Orchestrator

Coordinates the execution of all steps in the Minecraft skin generation pipeline.
"""

import asyncio
import logging
import time
import uuid
from typing import Dict, Any, Optional

from .models import (
    PipelineRequest, 
    PipelineResponse, 
    PipelineConfig, 
    StepResult,
    PipelineHealth
)

logger = logging.getLogger("pipeline-orchestrator")


class PipelineError(Exception):
    """Custom exception for pipeline errors."""
    
    def __init__(self, message: str, step: str, details: Optional[str] = None):
        self.message = message
        self.step = step
        self.details = details
        super().__init__(f"Pipeline failed at {step}: {message}")


class MinecraftSkinPipeline:
    """
    Main pipeline orchestrator that manages the execution of all steps.
    Uses direct function calls instead of HTTP for internal pipeline execution.
    """
    
    def __init__(self, config: Optional[PipelineConfig] = None):
        self.config = config or PipelineConfig()
        self.startup_time = time.time()
        self.execution_count = 0
        self.error_count = 0
        self.last_successful_execution: Optional[float] = None
        self.current_execution_context: Dict[str, Any] = {}
        self.last_successful_execution: Optional[str] = None
    
    async def execute(self, request: PipelineRequest) -> PipelineResponse:
        """
        Execute the complete pipeline from raw prompt to final output.
        
        Args:
            request: Pipeline request with raw prompt and configuration
            
        Returns:
            Complete pipeline response with all step results
            
        Raises:
            PipelineError: If any step fails and cannot be recovered
        """
        pipeline_id = f"pipe_{uuid.uuid4().hex[:8]}"
        start_time = time.time()
        
        logger.info(f"Starting pipeline execution {pipeline_id} for prompt: {request.prompt[:50]}...")
        
        response = PipelineResponse(
            pipeline_id=pipeline_id,
            status="running",
            total_processing_time_ms=0
        )
        
        try:
            self.execution_count += 1
            
            # Step 1: Prompt Normalization
            if self.config.enable_step1:
                step1_result = await self._execute_step1(request, pipeline_id)
                response.step1_result = step1_result
                # Store step1 data in execution context for step3
                self.current_execution_context["step1_data"] = step1_result.data
                logger.info(f"Pipeline {pipeline_id}: Step 1 completed successfully")
            
            # Step 2: Style Specification (Archetype Brain)
            if self.config.enable_step2 and response.step1_result:
                step2_result = await self._execute_step2(response.step1_result, pipeline_id)
                response.step2_result = step2_result
                logger.info(f"Pipeline {pipeline_id}: Step 2 completed successfully")
            
            # Step 3: UV Layout Planning
            if self.config.enable_step3 and response.step2_result:
                # Execute Step 3: UV Layout Planning
                step3_result = await self._execute_step3(response.step2_result, pipeline_id)
                response.step3_result = step3_result
                logger.info(f"Pipeline {pipeline_id}: Step 3 completed successfully")
            
            # Set final output (prioritize Step 3, then Step 2, then Step 1)
            if response.step3_result:
                response.final_output = response.step3_result.data
            elif response.step2_result:
                response.final_output = response.step2_result.data
            elif response.step1_result:
                response.final_output = response.step1_result.data
            
            # Calculate total processing time
            total_time = int((time.time() - start_time) * 1000)
            response.total_processing_time_ms = total_time
            response.status = "success"
            
            self.last_successful_execution = response.step1_result.timestamp if response.step1_result else None
            
            logger.info(f"Pipeline {pipeline_id} completed successfully in {total_time}ms")
            return response
            
        except PipelineError as e:
            self.error_count += 1
            total_time = int((time.time() - start_time) * 1000)
            response.total_processing_time_ms = total_time
            response.status = "failed"
            response.error = e.message
            response.failed_step = e.step
            
            logger.error(f"Pipeline {pipeline_id} failed at {e.step}: {e.message}")
            return response
            
        except Exception as e:
            self.error_count += 1
            total_time = int((time.time() - start_time) * 1000)
            response.total_processing_time_ms = total_time
            response.status = "failed"
            response.error = f"Unexpected error: {str(e)}"
            
            logger.error(f"Pipeline {pipeline_id} failed with unexpected error: {e}")
            return response
    
    async def _execute_step1(self, request: PipelineRequest, pipeline_id: str) -> StepResult:
        """Execute Step 1: Prompt Normalization using direct function call"""
        
        try:
            # Import Step 1 components
            from steps.step1_prompt_gateway.normalizer import normalize_prompt
            from steps.step1_prompt_gateway.models import NormalizedPrompt, Step1ProcessingInfo
            
            # Call Step 1 logic directly
            start_time = time.time()
            normalized_data = await normalize_prompt(
                raw_prompt=request.prompt.strip(),
                model_hint=request.model_hint,
                user_id=request.user_id
            )
            processing_time = int((time.time() - start_time) * 1000)
            
            # Create normalized prompt with proper enum handling
            normalized_data['model_hint'] = str(normalized_data.get('model_hint', 'steve')).replace('ModelHint.', '').lower()
            normalized_prompt = NormalizedPrompt(**normalized_data)
            
            processing_info = Step1ProcessingInfo(
                llm_used="deepseek-r1:1.5b",
                fallback_used=False,
                processing_time_ms=processing_time,
                safety_checks_passed=True
            )
            
            return StepResult(
                step="prompt_normalization",
                version="1.0",
                data=normalized_prompt.dict(),
                processing_info=processing_info.dict()
            )
            
        except Exception as e:
            raise PipelineError(
                message=f"Step 1 execution failed: {str(e)}",
                step="step1",
                details=str(e)
            )
    
    async def _execute_step2(self, step1_result: StepResult, pipeline_id: str) -> StepResult:
        """Execute Step 2: Style Specification Generation using direct function call"""
        
        try:
            # Import Step 2 components
            from steps.step2_archetype_brain.llm_client import generate_style_spec
            from steps.step2_archetype_brain.schemas import NormalizedPrompt, Step2ProcessingInfo
            
            # Convert Step 1 output to Step 2 input
            step2_input = NormalizedPrompt(**step1_result.data)
            
            # Call Step 2 logic directly
            start_time = time.time()
            style_spec = await generate_style_spec(step2_input)
            processing_time = int((time.time() - start_time) * 1000)
            
            processing_info = Step2ProcessingInfo(
                llm_used="mock-gpt-4",
                fallback_used=False,
                processing_time_ms=processing_time,
                archetype_detected="samurai"  # Could be detected based on theme
            )
            
            return StepResult(
                step="archetype_brain",
                version="1.0",
                data=style_spec.dict(),
                processing_info=processing_info.dict()
            )
            
        except Exception as e:
            raise PipelineError(
                message=f"Step 2 execution failed: {str(e)}",
                step="step2",
                details=str(e)
            )
    
    async def _execute_step3(self, step2_result: StepResult, pipeline_id: str) -> StepResult:
        """
        Execute Step 3: UV Layout Planning (LLM-powered)
        
        Args:
            step2_result: Result from Step 2 (style specification)
            pipeline_id: Unique identifier for this pipeline execution
            
        Returns:
            StepResult containing paint plan with UV assignments
        """
        try:
            from steps.step3_uv_planner.uv_planner import UVLayoutPlanner
            
            start_time = time.time()
            
            # Get style spec from Step 2
            style_spec = step2_result.data
            
            logger.info(f"Pipeline {pipeline_id}: Executing Step 3 (LLM-powered UV Layout Planning)")
            
            # Create LLM-powered UV planner
            uv_planner = UVLayoutPlanner()
            
            # Generate paint plan using LLM
            paint_plan = await uv_planner.generate_paint_plan(style_spec)
            
            processing_time = int((time.time() - start_time) * 1000)
            
            # Convert to dictionary for pipeline response
            paint_plan_dict = paint_plan.to_dict()
            
            logger.info(f"Pipeline {pipeline_id}: Step 3 completed - Generated {len(paint_plan.assignments)} UV assignments")
            
            # Create processing info
            processing_info = {
                "llm_used": "openai" if hasattr(uv_planner, 'openai_client') and uv_planner.openai_client else "fallback",
                "fallback_used": not (hasattr(uv_planner, 'openai_client') and uv_planner.openai_client),
                "processing_time_ms": processing_time,
                "assignments_generated": len(paint_plan.assignments),
                "model_type": style_spec.get("model", "steve")
            }
            
            return StepResult(
                step="uv_layout_planner",
                version="1.0",
                data=paint_plan_dict,
                processing_info=processing_info
            )
        
        except Exception as e:
            logger.error(f"Pipeline {pipeline_id}: Step 3 failed - {str(e)}")
            raise PipelineError(
                message=f"Step 3 execution failed: {str(e)}",
                step="step3",
                details=str(e)
            )

    async def health_check(self) -> PipelineHealth:
        """
        Check the health of the entire pipeline.
        """
        steps_status = {}
        overall_status = "healthy"
        
        # Check Step 1 (direct function availability)
        try:
            from steps.step1_prompt_gateway.normalizer import normalize_prompt
            steps_status["step1"] = "healthy"
        except ImportError:
            steps_status["step1"] = "unavailable"
            overall_status = "degraded"
        
        # Check Step 2 (direct function availability)  
        try:
            from steps.step2_archetype_brain.llm_client import generate_style_spec
            steps_status["step2"] = "healthy"
        except ImportError:
            steps_status["step2"] = "unavailable"
            overall_status = "degraded"
        
        # Check Step 3 (UV Layout Planner)
        try:
            from steps.step3_uv_planner.uv_planner import generate_uv_plan
            steps_status["step3"] = "healthy"
        except ImportError:
            steps_status["step3"] = "unavailable"
            overall_status = "degraded"
        
        # Calculate error rate
        error_rate = 0.0
        if self.execution_count > 0:
            error_rate = self.error_count / self.execution_count
        
        return PipelineHealth(
            status=overall_status,
            steps_status=steps_status,
            total_uptime_seconds=time.time() - self.startup_time,
            last_successful_execution=self.last_successful_execution,
            error_rate=error_rate
        )
    
    async def close(self):
        """Clean up resources."""
        # No HTTP client to close anymore
        pass
