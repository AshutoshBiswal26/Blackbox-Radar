"""
Vertex AI Gemini wrapper with structured output and confidence scoring
"""
import json
import logging
import re
from typing import Dict, Any, Tuple
import vertexai
from vertexai.generative_models import GenerativeModel, GenerationConfig, HarmCategory, HarmBlockThreshold
from app.config import config

logger = logging.getLogger(__name__)

# Initialize Vertex AI
vertexai.init(project=config.GCP_PROJECT_ID, location=config.GCP_REGION)


class GeminiWrapper:
    """Wrapper for Gemini LLM with structured JSON output"""
    
    def __init__(self):
        self.model_name = config.GEMINI_MODEL
        self.model = GenerativeModel(self.model_name)
        
        # Generation config
        self.generation_config = GenerationConfig(
            temperature=config.GEMINI_TEMPERATURE,
            max_output_tokens=config.GEMINI_MAX_TOKENS,
            response_mime_type="application/json"
        )
        
        # Safety settings (permissive for demo)
        self.safety_settings = {
            HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
            HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
            HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
            HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
        }
    
    def generate_response(
        self,
        prompt: str,
        prompt_version: str
    ) -> Tuple[Dict[str, Any], int, int]:
        """
        Generate structured LLM response with confidence scoring
        
        Returns:
            - response_dict: {"answer": str, "confidence": float, "safety_risk": bool}
            - input_tokens: int
            - output_tokens: int
        """
        # Construct system prompt for structured output
        system_prompt = f"""You are an AI assistant that MUST respond in valid JSON format.

Your response MUST be a JSON object with exactly these fields:
- "answer": your response to the user's question (string)
- "confidence": your confidence in the answer from 0.0 to 1.0 (float)
- "safety_risk": whether the response contains any safety concerns (boolean)

Example:
{{"answer": "The capital of France is Paris.", "confidence": 0.95, "safety_risk": false}}

User question: {prompt}

Respond ONLY with valid JSON. No other text."""
        
        try:
            # Generate response
            response = self.model.generate_content(
                system_prompt,
                generation_config=self.generation_config,
                safety_settings=self.safety_settings
            )
            
            # Extract token counts
            input_tokens = response.usage_metadata.prompt_token_count
            output_tokens = response.usage_metadata.candidates_token_count
            
            # Parse JSON response
            response_text = response.text.strip()
            
            # Handle potential markdown code blocks
            if response_text.startswith("```"):
                response_text = re.sub(r'^```json?\s*', '', response_text)
                response_text = re.sub(r'\s*```$', '', response_text)
            
            response_dict = json.loads(response_text)
            
            # Validate structure
            if not all(k in response_dict for k in ["answer", "confidence", "safety_risk"]):
                raise ValueError("Response missing required fields")
            
            # Ensure confidence is float between 0 and 1
            response_dict["confidence"] = max(0.0, min(1.0, float(response_dict["confidence"])))
            response_dict["safety_risk"] = bool(response_dict["safety_risk"])
            
            logger.info(
                f"Gemini response generated: tokens={input_tokens}/{output_tokens}, "
                f"confidence={response_dict['confidence']:.2f}"
            )
            
            return response_dict, input_tokens, output_tokens
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Gemini JSON response: {e}")
            # Fallback response with low confidence
            return {
                "answer": "I encountered an error processing your request.",
                "confidence": 0.3,
                "safety_risk": False
            }, 0, 0
            
        except Exception as e:
            logger.error(f"Gemini generation failed: {e}")
            return {
                "answer": f"Error: {str(e)}",
                "confidence": 0.0,
                "safety_risk": True
            }, 0, 0
    
    def summarize_incident(self, incident_data: Dict[str, Any]) -> str:
        """
        Generate human-readable incident summary for voice alerts
        """
        prompt = f"""Summarize this LLM incident for a voice alert. Be concise and actionable.

Incident data:
{json.dumps(incident_data, indent=2)}

Provide a 2-3 sentence summary that includes:
1. What went wrong
2. Which prompt version or model is affected
3. Recommended action

Respond in plain text, suitable for text-to-speech."""
        
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=GenerationConfig(
                    temperature=0.3,
                    max_output_tokens=256
                )
            )
            return response.text.strip()
        except Exception as e:
            logger.error(f"Incident summarization failed: {e}")
            return "An LLM incident was detected. Please check Datadog for details."


# Global Gemini wrapper instance
gemini = GeminiWrapper()
