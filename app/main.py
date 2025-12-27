"""
LLM Blackbox Radar - FastAPI entrypoint
Voice-driven, end-to-end observability & incident response for Gemini-powered LLM systems
"""
import time
import logging
from typing import Dict, Any
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, Field
from app.config import config
from app.gemini import gemini
from app.telemetry import telemetry
from app.incidents import incident_handler
from app.elevenlabs import elevenlabs

# Configure logging
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI
app = FastAPI(
    title="LLM Blackbox Radar",
    description="Voice-driven, end-to-end observability & incident response for Gemini-powered LLM systems",
    version="1.0.0"
)


# Request/Response models
class LLMRequest(BaseModel):
    """LLM inference request"""
    prompt: str = Field(..., description="User prompt for LLM")
    prompt_version: str = Field(default=config.PROMPT_VERSION, description="Prompt version for tracking")


class LLMResponse(BaseModel):
    """LLM inference response with telemetry"""
    answer: str
    confidence: float
    safety_risk: bool
    metadata: Dict[str, Any]


class IncidentWebhook(BaseModel):
    """Datadog incident webhook payload"""
    title: str
    body: str = ""
    tags: list = []
    severity: str = "unknown"
    alert_type: str = "unknown"


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "service": "llm-blackbox-radar",
        "status": "operational",
        "version": "1.0.0",
        "model": config.GEMINI_MODEL,
        "prompt_version": config.PROMPT_VERSION
    }


@app.get("/health")
async def health():
    """Kubernetes/Cloud Run health check"""
    return {"status": "healthy"}


@app.post("/generate", response_model=LLMResponse)
async def generate_llm_response(request: LLMRequest):
    """
    Generate LLM response with full observability
    
    This endpoint:
    1. Calls Gemini with structured output
    2. Calculates confidence and cost
    3. Emits ALL telemetry to Datadog
    4. Returns structured response
    """
    start_time = time.time()
    
    try:
        # Generate Gemini response
        response_dict, input_tokens, output_tokens = gemini.generate_response(
            prompt=request.prompt,
            prompt_version=request.prompt_version
        )
        
        # Calculate latency
        latency_ms = (time.time() - start_time) * 1000
        
        # Calculate cost
        cost_usd = (
            (input_tokens / 1000) * config.COST_PER_1K_INPUT_TOKENS +
            (output_tokens / 1000) * config.COST_PER_1K_OUTPUT_TOKENS
        )
        
        # Emit telemetry to Datadog (MANDATORY - all metrics)
        telemetry.emit_llm_metrics(
            latency_ms=latency_ms,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost_usd=cost_usd,
            confidence=response_dict["confidence"],
            safety_flag=response_dict["safety_risk"],
            prompt_version=request.prompt_version,
            model=config.GEMINI_MODEL
        )
        
        # Build response
        return LLMResponse(
            answer=response_dict["answer"],
            confidence=response_dict["confidence"],
            safety_risk=response_dict["safety_risk"],
            metadata={
                "latency_ms": round(latency_ms, 2),
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "cost_usd": round(cost_usd, 6),
                "model": config.GEMINI_MODEL,
                "prompt_version": request.prompt_version
            }
        )
        
    except Exception as e:
        logger.error(f"LLM generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"LLM generation failed: {str(e)}")


@app.post("/incident")
async def handle_incident(webhook: IncidentWebhook):
    """
    Handle Datadog incident webhook
    
    Flow:
    1. Receive incident from Datadog
    2. Summarize with Gemini
    3. Generate voice alert with ElevenLabs
    4. Return incident response
    """
    logger.info(f"Incident webhook received: {webhook.title}")
    
    try:
        result = incident_handler.process_incident(webhook.dict())
        return JSONResponse(content=result)
        
    except Exception as e:
        logger.error(f"Incident handling failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/incident/voice")
async def handle_incident_with_voice(webhook: IncidentWebhook):
    """
    Handle incident and return voice alert audio
    
    Same as /incident but returns MP3 audio file
    """
    logger.info(f"Incident webhook with voice received: {webhook.title}")
    
    try:
        # Process incident
        result = incident_handler.process_incident(webhook.dict())
        
        # Generate voice
        voice_text = result.get("voice_text", "")
        audio_bytes = elevenlabs.generate_voice_alert(voice_text)
        
        if audio_bytes:
            return Response(
                content=audio_bytes,
                media_type="audio/mpeg",
                headers={
                    "Content-Disposition": f"attachment; filename=incident_alert.mp3"
                }
            )
        else:
            return JSONResponse(
                content={"error": "Voice generation failed", "result": result},
                status_code=500
            )
            
    except Exception as e:
        logger.error(f"Incident voice handling failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler with logging"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": str(exc)}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=config.PORT,
        log_level=config.LOG_LEVEL.lower()
    )
