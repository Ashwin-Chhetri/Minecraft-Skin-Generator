# prompt_gateway/normalizer.py
"""
Prompt Normalization Module

This module handles the conversion of raw user prompts into structured JSON
using AI-powered normalization with fallback to rule-based parsing.
"""

from typing import Dict, Any, Optional
import json
import logging
import hashlib
import re
import httpx
import asyncio

logger = logging.getLogger("prompt-normalizer")

# --- Deterministic filters (example) ---
# Expand these lists with real data in prod.
BRAND_BLOCKLIST = [r"\b(darth vader|mario|cristiano ronaldo|michael jackson)\b"]
SEXUAL_REGEX = [r"(?i)\b(nude|naked|sex|porn)\b"]
HATE_REGEX = [r"(?i)\b(slur1|slur2)\b"]  # replace with real slurs
PROFANITY_REGEX = [r"(?i)\b(fuck|shit)\b"]

def check_blocklists(text: str) -> Optional[str]:
    """
    Check if text contains any blocked content.
    
    Args:
        text: The text to check
        
    Returns:
        The matched regex pattern if blocked content found, None otherwise
    """
    t = text.lower()
    for rx in BRAND_BLOCKLIST + SEXUAL_REGEX + HATE_REGEX + PROFANITY_REGEX:
        if re.search(rx, t):
            return rx
    return None

def deterministic_seed(s: str) -> int:
    """
    Generate a deterministic seed from a string.
    
    Args:
        s: Input string
        
    Returns:
        Deterministic integer seed
    """
    h = hashlib.sha256(s.encode("utf-8")).hexdigest()
    return int(h[:15], 16) % 10**9

def load_system_prompt() -> str:
    """
    Load the system prompt from file.
    
    Returns:
        System prompt text
    """
    try:
        # Use relative path from project root
        import os
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        prompt_path = os.path.join(project_root, "SystemPrompt", "step1_normalize_user_prompt.md")
        with open(prompt_path, "r") as f:
            return f.read().strip()
    except Exception as e:
        logger.error(f"Failed to load system prompt: {e}")
        return "You are a helpful assistant that normalizes prompts for Minecraft skin generation."

async def call_normalizer_llm(raw_prompt: str, model_hint: Optional[str], seed_hint: int) -> Dict[str, Any]:
    """
    Call the free LLM API from mlvoca.com to normalize the prompt.
    Retries a few times with exponential backoff to reduce transient failures.
    Returns a dict: { "normalized": {...} | None, "llm_raw": "...", "llm_ok": bool }
    """
    system_prompt = load_system_prompt()
    full_prompt = f"{system_prompt}\n\nUser Request: {raw_prompt}\n\nPlease normalize this into valid JSON according to the schema."

    payload = {
        "model": "deepseek-r1:1.5b",
        "prompt": full_prompt,
        "stream": False,
        "format": "json"
    }

    max_retries = 2
    backoff = 1.0

    for attempt in range(0, max_retries + 1):
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                headers = {"User-Agent": "minecraft-skin-normalizer/1.0"}
                response = await client.post("https://mlvoca.com/api/generate", json=payload, headers=headers)
                response.raise_for_status()
                result = response.json()
                llm_response = result.get("response", "").strip()

                # Try to parse the JSON response
                try:
                    llm_json = json.loads(llm_response)
                    # Transform LLM JSON into our normalized shape (this will fill what LLM provided)
                    normalized = transform_llm_response(llm_json, raw_prompt, model_hint, seed_hint)
                    return {"normalized": normalized, "llm_raw": llm_response, "llm_ok": True}
                except json.JSONDecodeError:
                    # LLM responded but we couldn't parse JSON — log and return failure for caller
                    logger.warning("Failed to parse LLM JSON response. Raw response: %s", (llm_response[:1000] + "...") if llm_response else "")
                    return {"normalized": None, "llm_raw": llm_response, "llm_ok": False}

        except Exception as e:
            logger.warning(f"LLM API call attempt {attempt+1} failed: {e}")
            if attempt < max_retries:
                await asyncio.sleep(backoff)
                backoff *= 2
                continue
            else:
                logger.error(f"LLM API call failed after {max_retries+1} attempts: {e}")
                return {"normalized": None, "llm_raw": "", "llm_ok": False}

def transform_llm_response(llm_data: Dict[str, Any], raw_prompt: str, model_hint: Optional[str], seed_hint: int) -> Dict[str, Any]:
    """
    Transform and validate the LLM response to match our Pydantic schema.
    
    Args:
        llm_data: Raw response from LLM
        raw_prompt: Original user prompt
        model_hint: Model hint from user
        seed_hint: Deterministic seed
        
    Returns:
        Transformed and validated dictionary
    """
    logger.info(f"Transforming LLM response: {llm_data}")
    
    normalized = {}
    
    # Basic fields with validation
    normalized["theme"] = str(llm_data.get("theme", "generic character"))
    
    # Ensure vibe is a list
    vibe = llm_data.get("vibe", [])
    if isinstance(vibe, str):
        normalized["vibe"] = [vibe]
    elif isinstance(vibe, list):
        normalized["vibe"] = [str(v) for v in vibe if v]
    else:
        normalized["vibe"] = []
    
    # Ensure materials is a list
    materials = llm_data.get("materials", [])
    if isinstance(materials, str):
        normalized["materials"] = [materials]
    elif isinstance(materials, list):
        normalized["materials"] = [str(m) for m in materials if m]
    else:
        normalized["materials"] = []
    
    # Species
    species = llm_data.get("species")
    normalized["species"] = str(species) if species else None
    
    # Ensure base_layer is a list
    base_layer = llm_data.get("base_layer", [])
    if isinstance(base_layer, str):
        normalized["base_layer"] = [base_layer]
    elif isinstance(base_layer, list):
        normalized["base_layer"] = [str(b) for b in base_layer if b]
    else:
        normalized["base_layer"] = []
    
    # Ensure overlay_layer is a list
    overlay_layer = llm_data.get("overlay_layer", [])
    if isinstance(overlay_layer, str):
        normalized["overlay_layer"] = [overlay_layer]
    elif isinstance(overlay_layer, list):
        normalized["overlay_layer"] = [str(o) for o in overlay_layer if o]
    else:
        normalized["overlay_layer"] = []
    
    # Ensure accessories is a list
    accessories = llm_data.get("accessories", [])
    if isinstance(accessories, str):
        normalized["accessories"] = [accessories]
    elif isinstance(accessories, list):
        normalized["accessories"] = [str(a) for a in accessories if a]
    else:
        normalized["accessories"] = []
    
    # Face expression
    face_expression = llm_data.get("face_expression")
    normalized["face_expression"] = str(face_expression) if face_expression else None
    
    # Cute scale
    try:
        cute_scale = float(llm_data.get("cute_scale", 0.5))
        normalized["cute_scale"] = max(0.0, min(1.0, cute_scale))
    except (ValueError, TypeError):
        normalized["cute_scale"] = 0.5
    
    # Clean up model_hint and ensure it's valid
    model_hint_value = str(llm_data.get("model_hint", model_hint or "steve")).replace("ModelHint.", "").lower()
    if model_hint_value not in ['steve', 'alex']:
        model_hint_value = 'steve'  # Default to steve for invalid values
    normalized["model_hint"] = model_hint_value
    
    # Ensure seed_hint is an integer
    try:
        seed_hint_raw = llm_data.get("seed_hint", seed_hint)
        normalized["seed_hint"] = int(seed_hint_raw) if seed_hint_raw is not None else seed_hint
    except (ValueError, TypeError):
        normalized["seed_hint"] = seed_hint
        
    normalized["raw_prompt"] = raw_prompt
    
    # Handle color_intent - convert list to dict structure if needed
    color_intent = llm_data.get("color_intent", {})
    if isinstance(color_intent, list):
        # If it's a list, try to categorize colors
        colors = [str(c) for c in color_intent if c]
        normalized["color_intent"] = {
            "primary": colors[:2] if len(colors) >= 2 else colors,
            "secondary": colors[2:4] if len(colors) > 2 else [],
            "accents": colors[4:] if len(colors) > 4 else []
        }
    elif isinstance(color_intent, dict):
        # Handle typo where LLM might return "accent" instead of "accents"
        normalized["color_intent"] = {
            "primary": color_intent.get("primary", []) if isinstance(color_intent.get("primary"), list) else [],
            "secondary": color_intent.get("secondary", []) if isinstance(color_intent.get("secondary"), list) else [],
            "accents": color_intent.get("accents", color_intent.get("accent", [])) if isinstance(color_intent.get("accents", color_intent.get("accent", [])), list) else []
        }
    else:
        normalized["color_intent"] = {"primary": [], "secondary": [], "accents": []}
    
    # Handle wow_emphasis - convert list to dict structure if needed
    wow_emphasis = llm_data.get("wow_emphasis", {})
    if isinstance(wow_emphasis, list):
        # Convert list to dict with default values
        emphasis_dict = {"depth": 0.5, "accessories": 0.5, "contrast": 0.5}
        
        for item in wow_emphasis:
            if isinstance(item, str) and item.lower() in ["depth", "accessories", "contrast"]:
                emphasis_dict[item.lower()] = 0.8  # High emphasis
            elif isinstance(item, dict):
                # Handle case where it's a list of dicts
                for key, value in item.items():
                    if key.lower() in ["depth", "accessories", "contrast"]:
                        try:
                            emphasis_dict[key.lower()] = max(0.0, min(1.0, float(value)))
                        except (ValueError, TypeError):
                            pass
        normalized["wow_emphasis"] = emphasis_dict
    elif isinstance(wow_emphasis, dict):
        try:
            normalized["wow_emphasis"] = {
                "depth": max(0.0, min(1.0, float(wow_emphasis.get("depth", 0.5)))),
                "accessories": max(0.0, min(1.0, float(wow_emphasis.get("accessories", 0.5)))),
                "contrast": max(0.0, min(1.0, float(wow_emphasis.get("contrast", 0.5))))
            }
        except (ValueError, TypeError):
            normalized["wow_emphasis"] = {"depth": 0.5, "accessories": 0.5, "contrast": 0.5}
    else:
        normalized["wow_emphasis"] = {"depth": 0.5, "accessories": 0.5, "contrast": 0.5}
    
    # Handle symbol
    symbol = llm_data.get("symbol")
    if symbol and isinstance(symbol, dict):
        location = symbol.get("location")
        style = symbol.get("style") 
        size = symbol.get("size")
        if location or style or size:  # Only include if at least one field is present
            normalized["symbol"] = {
                "location": str(location) if location else None,
                "style": str(style) if style else None,
                "size": str(size) if size else None
            }
        else:
            normalized["symbol"] = None
    else:
        normalized["symbol"] = None
    
    # Post-sanity checks
    # If LLM returned very generic theme values, make theme empty so caller can fallback/merge
    if isinstance(normalized.get("theme", ""), str) and normalized.get("theme", "").strip().lower() in ["generic character", "generic", "none"]:
        normalized["theme"] = ""

    # Ensure vibe is normalized as short tag strings (no long sentences) and lower-cased
    try:
        normalized["vibe"] = [v.strip().lower() for v in normalized.get("vibe", []) if v and isinstance(v, str) and len(v.strip()) < 30]
    except Exception:
        normalized["vibe"] = []

    logger.info(f"Transformed result: {normalized}")
    return normalized

async def normalize_prompt(raw_prompt: str, model_hint: Optional[str] = None, user_id: Optional[str] = None) -> Dict[str, Any]:
    """
    Main function to normalize a raw prompt into structured data.
    Attempts LLM first; (fallback parser removed - prefer LLM-only creative responses).
    """
    blocked = check_blocklists(raw_prompt)
    if blocked:
        logger.info("Blocked prompt: %s due to %s", raw_prompt, blocked)
        raise ValueError(f"DISALLOWED content (rule matched: {blocked})")

    seed = deterministic_seed(raw_prompt)

    # Call LLM
    llm_result = await call_normalizer_llm(raw_prompt, model_hint, seed)
    llm_ok = llm_result.get("llm_ok", False)
    llm_raw = llm_result.get("llm_raw", "")

    if llm_ok and llm_result.get("normalized"):
        normalized = llm_result["normalized"]
        fallback_used = False
    else:
        logger.error("LLM normalization failed and fallback has been disabled.")
        raise RuntimeError("LLM normalization failed; fallback parser disabled")

    # Ensure unique vibe values
    normalized["vibe"] = list(dict.fromkeys(normalized.get("vibe", [])))

    # Attach processing info we can persist upstream
    processing_info = {
        "llm_used": "deepseek-r1:1.5b" if llm_ok else None,
        "fallback_used": fallback_used,
        "processing_time_ms": None,
        "safety_checks_passed": True,
        "llm_raw": (llm_raw[:1000] + "...") if llm_raw else ""
    }

    # Return a flat normalized object expected by downstream validators (e.g. Pydantic NormalizedPrompt)
    # Embed processing_info inside the normalized dict for traceability and keep metadata under _meta.
    normalized["processing_info"] = processing_info
    normalized["_meta"] = {
        "step": "prompt_normalization",
        "version": "1.0",
        "timestamp": __import__("datetime").datetime.utcnow().isoformat()
    }

    return normalized

# NOTE: fallback_normalizer removed intentionally to prefer creative LLM responses.