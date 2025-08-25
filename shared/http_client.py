# shared/http_client.py
"""
HTTP Client utilities for inter-service communication.
"""

import httpx
from typing import Optional, Dict, Any


def create_http_client(timeout: float = 30.0) -> httpx.AsyncClient:
    """
    Create a configured HTTP client for pipeline communication.
    
    Args:
        timeout: Request timeout in seconds
        
    Returns:
        Configured AsyncClient instance
    """
    return httpx.AsyncClient(
        timeout=timeout,
        headers={
            "User-Agent": "MinecraftSkinGenerator-Pipeline/1.0",
            "Content-Type": "application/json"
        }
    )


async def make_api_request(
    client: httpx.AsyncClient,
    method: str,
    url: str,
    json_data: Optional[Dict[str, Any]] = None,
    params: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Make an API request with proper error handling.
    
    Args:
        client: HTTP client to use
        method: HTTP method (GET, POST, etc.)
        url: Request URL
        json_data: JSON payload for POST requests
        params: Query parameters for GET requests
        
    Returns:
        JSON response data
        
    Raises:
        httpx.HTTPStatusError: If request fails
    """
    if method.upper() == "POST":
        response = await client.post(url, json=json_data)
    elif method.upper() == "GET":
        response = await client.get(url, params=params)
    else:
        raise ValueError(f"Unsupported HTTP method: {method}")
    
    response.raise_for_status()
    return response.json()
