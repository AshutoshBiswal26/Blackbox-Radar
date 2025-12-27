"""
Configuration and environment settings for LLM Blackbox Radar
"""
import os
from typing import Optional

class Config:
    """Application configuration"""
    
    # Google Cloud
    GCP_PROJECT_ID: str = os.getenv("GCP_PROJECT_ID", "")
    GCP_REGION: str = os.getenv("GCP_REGION", "us-central1")
    
    # Vertex AI / Gemini
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
    GEMINI_TEMPERATURE: float = float(os.getenv("GEMINI_TEMPERATURE", "0.7"))
    GEMINI_MAX_TOKENS: int = int(os.getenv("GEMINI_MAX_TOKENS", "1024"))
    
    # Datadog
    DD_API_KEY: str = os.getenv("DD_API_KEY", "")
    DD_APP_KEY: str = os.getenv("DD_APP_KEY", "")
    DD_SITE: str = os.getenv("DD_SITE", "datadoghq.com")
    DD_SERVICE: str = os.getenv("DD_SERVICE", "llm-blackbox-radar")
    DD_ENV: str = os.getenv("DD_ENV", "demo")
    DD_VERSION: str = os.getenv("DD_VERSION", "1.0.0")
    
    # ElevenLabs
    ELEVENLABS_API_KEY: str = os.getenv("ELEVENLABS_API_KEY", "")
    ELEVENLABS_VOICE_ID: str = os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")  # Default: Rachel
    
    # Application
    PORT: int = int(os.getenv("PORT", "8080"))
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # Prompt versioning
    PROMPT_VERSION: str = os.getenv("PROMPT_VERSION", "v1")
    
    # Cost estimation (USD per 1K tokens - approximate Gemini pricing)
    COST_PER_1K_INPUT_TOKENS: float = 0.00025  # $0.25 per 1M tokens
    COST_PER_1K_OUTPUT_TOKENS: float = 0.0005  # $0.50 per 1M tokens

config = Config()
