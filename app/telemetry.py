"""
Datadog telemetry emission for LLM observability
"""
import time
import logging
from typing import Dict, Any, Optional
from datadog import initialize, statsd
from datadog.api import Event
from app.config import config

# Initialize Datadog
options = {
    'api_key': config.DD_API_KEY,
    'app_key': config.DD_APP_KEY,
    'api_host': f'https://api.{config.DD_SITE}'
}

if config.DD_API_KEY:
    initialize(**options)

logger = logging.getLogger(__name__)


class TelemetryEmitter:
    """Emits LLM telemetry to Datadog per-request"""
    
    def __init__(self):
        self.service = config.DD_SERVICE
        self.env = config.DD_ENV
        
    def emit_llm_metrics(
        self,
        latency_ms: float,
        input_tokens: int,
        output_tokens: int,
        cost_usd: float,
        confidence: float,
        safety_flag: bool,
        prompt_version: str,
        model: str,
        tags: Optional[Dict[str, str]] = None
    ):
        """
        Emit ALL required LLM metrics to Datadog
        
        This is called on EVERY LLM request to ensure complete observability
        """
        base_tags = [
            f"service:{self.service}",
            f"env:{self.env}",
            f"prompt_version:{prompt_version}",
            f"model:{model}"
        ]
        
        if tags:
            base_tags.extend([f"{k}:{v}" for k, v in tags.items()])
        
        # Emit all metrics (DO NOT skip any)
        statsd.gauge('llm.request.latency_ms', latency_ms, tags=base_tags)
        statsd.gauge('llm.tokens.input', input_tokens, tags=base_tags)
        statsd.gauge('llm.tokens.output', output_tokens, tags=base_tags)
        statsd.gauge('llm.cost.usd', cost_usd, tags=base_tags)
        statsd.gauge('llm.response.confidence', confidence, tags=base_tags)
        statsd.gauge('llm.safety.flag', 1 if safety_flag else 0, tags=base_tags)
        
        # Increment request counter
        statsd.increment('llm.requests.total', tags=base_tags)
        
        logger.info(
            f"Telemetry emitted: latency={latency_ms}ms, "
            f"tokens={input_tokens}/{output_tokens}, "
            f"cost=${cost_usd:.6f}, "
            f"confidence={confidence:.2f}, "
            f"safety_flag={safety_flag}"
        )
    
    def emit_incident_event(
        self,
        title: str,
        text: str,
        alert_type: str = "error",
        tags: Optional[list] = None
    ):
        """Emit Datadog event for incident tracking"""
        event_tags = tags or []
        event_tags.extend([f"service:{self.service}", f"env:{self.env}"])
        
        try:
            Event.create(
                title=title,
                text=text,
                alert_type=alert_type,
                tags=event_tags
            )
            logger.info(f"Datadog event created: {title}")
        except Exception as e:
            logger.error(f"Failed to create Datadog event: {e}")


# Global telemetry emitter instance
telemetry = TelemetryEmitter()
