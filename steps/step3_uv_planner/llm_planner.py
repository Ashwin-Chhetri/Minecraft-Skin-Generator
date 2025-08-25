"""
LLM-powered assignment proposal for Step 3 UV Layout Planner.

Generates semantic paint assignments using OpenAI or fallback to deterministic rules.
"""

import json
import logging
import os
from typing import Dict, List, Any, Optional
from pathlib import Path

# Try to import OpenAI
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    openai = None

logger = logging.getLogger(__name__)


def _load_system_prompt() -> str:
    """Load the system prompt for UV layout planning."""
    try:
        project_root = Path(__file__).parent.parent.parent
        prompt_file = project_root / "SystemPrompt" / "step3_uv_layout_planner.md"
        
        if prompt_file.exists():
            with open(prompt_file, "r", encoding="utf-8") as f:
                return f.read()
        else:
            logger.warning(f"System prompt file not found at {prompt_file}")
            return _get_fallback_system_prompt()
    except Exception as e:
        logger.error(f"Failed to load system prompt: {e}")
        return _get_fallback_system_prompt()


def _get_fallback_system_prompt() -> str:
    """Fallback system prompt if file loading fails."""
    return """You are a Minecraft skin UV layout planner. Convert StyleSpec to PaintPlan assignments.

Return JSON format:
{
  "assignments": [
    {"part": "head.base.front", "ops": [["gradient", {"material": "fabric", "color": "#DBAC75"}]]},
    {"part": "body.base.front", "ops": [["armor_panel", {"material": "metal_lacquer"}]]}
  ]
}

Use base layer for skin/clothing, overlay for armor/accessories."""


async def _call_llm_api(style_spec: Dict[str, Any]) -> Optional[List[Dict]]:
    """
    Call OpenAI API to generate semantic assignments.
    
    Args:
        style_spec: Style specification from Step 2
        
    Returns:
        List of semantic assignments or None if failed
    """
    if not OPENAI_AVAILABLE:
        logger.info("OpenAI not available")
        return None
        
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "your_openai_api_key_here":
        logger.info("No valid OpenAI API key found")
        return None
        
    try:
        client = openai.OpenAI(api_key=api_key)
        system_prompt = _load_system_prompt()
        style_spec_json = json.dumps(style_spec, indent=2)
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Create UV assignments for this StyleSpec:\n\n{style_spec_json}"}
        ]
        
        response = client.chat.completions.create(
            model="gpt-4",
            messages=messages,
            temperature=0.7,
            max_tokens=2000,
            response_format={"type": "json_object"}
        )
        
        llm_response = response.choices[0].message.content
        response_data = json.loads(llm_response)
        
        if "assignments" in response_data:
            logger.info(f"LLM generated {len(response_data['assignments'])} assignments")
            return response_data["assignments"]
        else:
            logger.warning("LLM response missing 'assignments' field")
            return None
            
    except Exception as e:
        logger.error(f"LLM API call failed: {e}")
        return None


def _create_fallback_assignments(style_spec: Dict[str, Any]) -> List[Dict]:
    """
    Create deterministic fallback assignments from style spec.
    
    Args:
        style_spec: Style specification from Step 2
        
    Returns:
        List of semantic assignments
    """
    logger.info("Creating fallback assignments")
    
    # Extract data from StyleSpec
    model = style_spec.get("model", "steve")
    palette = style_spec.get("palette", {})
    materials = style_spec.get("materials", {})
    face = style_spec.get("face", {})
    accessories = style_spec.get("accessories", [])
    
    # Get colors
    primary_colors = palette.get("primary", ["#8B4513"])
    secondary_colors = palette.get("secondary", ["#654321"])
    accent_colors = palette.get("accents", ["#C0C0C0"])
    
    skin_tone = primary_colors[0] if primary_colors else "#DBAC75"
    clothing_color = secondary_colors[0] if secondary_colors else "#8B4513"
    accent_color = accent_colors[0] if accent_colors else "#C0C0C0"
    
    assignments = []
    
    # Head base - skin/face
    head_ops = [["gradient", {"material": "fabric", "color": skin_tone}]]
    if face and face.get("eyes"):
        head_ops.append(["eye_slot", {"style": face["eyes"]}])
    assignments.append({
        "part": "head.base.front",
        "ops": head_ops
    })
    
    # Body base - clothing
    body_ops = [["gradient", {"material": "fabric", "color": clothing_color}]]
    assignments.append({
        "part": "body.base.front", 
        "ops": body_ops
    })
    
    # Arms - skin tone
    for arm in ["right_arm", "left_arm"]:
        assignments.append({
            "part": f"{arm}.base.front",
            "ops": [["gradient", {"material": "fabric", "color": skin_tone}]]
        })
    
    # Legs - skin tone or clothing
    for leg in ["right_leg", "left_leg"]:
        assignments.append({
            "part": f"{leg}.base.front",
            "ops": [["gradient", {"material": "fabric", "color": skin_tone}]]
        })
    
    # Add overlay accessories
    if "helmet" in accessories or "visor" in accessories:
        assignments.append({
            "part": "head.overlay.front",
            "ops": [["crest", {"material": "metal", "color": accent_color}]]
        })
        
    if "armor" in accessories or "chest_plate" in accessories:
        assignments.append({
            "part": "body.overlay.front",
            "ops": [["armor_panel", {"material": "metal_lacquer", "color": accent_color}]]
        })
        
    if "shoulder_guards" in accessories or "pauldron" in accessories:
        for arm in ["right_arm", "left_arm"]:
            assignments.append({
                "part": f"{arm}.overlay.front",
                "ops": [["pauldron", {"material": "metal", "color": accent_color}]]
            })
    
    logger.info(f"Generated {len(assignments)} fallback assignments")
    return assignments


def propose_assignments(style_spec: Dict[str, Any], use_llm: bool = True) -> List[Dict]:
    """
    Propose semantic paint assignments from style specification.
    
    Args:
        style_spec: Style specification from Step 2
        use_llm: Whether to use LLM (if available) or fallback
        
    Returns:
        List of semantic assignments without UV coordinates
        Format: [{"part": "head.base.front", "ops": [["op_name", {...}]]}]
    """
    # Check environment variable
    use_step3_llm = os.getenv("USE_STEP3_LLM", "True").lower() == "true"
    use_llm = use_llm and use_step3_llm
    
    if use_llm:
        # Try LLM approach
        try:
            import asyncio
            # Check if we're already in an event loop
            try:
                loop = asyncio.get_running_loop()
                # We're in an event loop, create a task instead
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(asyncio.run, _call_llm_api(style_spec))
                    llm_result = future.result(timeout=30)  # 30 second timeout
            except RuntimeError:
                # No event loop running, safe to use asyncio.run()
                llm_result = asyncio.run(_call_llm_api(style_spec))
            
            if llm_result:
                return llm_result
        except Exception as e:
            logger.warning(f"LLM proposal failed, falling back: {e}")
    
    # Fallback to deterministic approach
    return _create_fallback_assignments(style_spec)
