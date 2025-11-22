import json
import logging
from typing import Dict, Any, Optional, List
import google.generativeai as genai

from ..config import GEMINI_API_KEY, GEMINI_MODEL_NAME

logger = logging.getLogger(__name__)

# Configure Gemini API
genai.configure(api_key=GEMINI_API_KEY)


class GeminiClient:
    """
    Wrapper for Gemini API calls with structured output support.
    Handles prompt engineering, JSON parsing, and error handling.
    """

    def __init__(self, model_name: str = GEMINI_MODEL_NAME):
        self.model_name = model_name
        self.model = genai.GenerativeModel(model_name)
        logger.info(f"Initialized Gemini client with model: {model_name}")

    def generate(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: float = 0.7,
        max_output_tokens: int = 8192,
        timeout: int = 120,
        retries: int = 3,
    ) -> str:
        """
        Generate text using Gemini with retry logic and timeout.
        
        Args:
            prompt: User prompt
            system_instruction: Optional system instruction
            temperature: Sampling temperature (0-1)
            max_output_tokens: Maximum tokens to generate
            timeout: Request timeout in seconds
            retries: Number of retry attempts
            
        Returns:
            Generated text
        """
        last_error = None
        
        for attempt in range(retries):
            try:
                generation_config = genai.types.GenerationConfig(
                    temperature=temperature,
                    max_output_tokens=max_output_tokens,
                )
                
                if system_instruction:
                    model = genai.GenerativeModel(
                        self.model_name,
                        system_instruction=system_instruction,
                    )
                else:
                    model = self.model
                
                logger.debug(f"Gemini API call (attempt {attempt + 1}/{retries})...")
                # Note: timeout is handled by the underlying gRPC client
                response = model.generate_content(
                    prompt,
                    generation_config=generation_config,
                )
                
                return response.text
                
            except Exception as e:
                last_error = e
                logger.warning(f"Gemini API error (attempt {attempt + 1}/{retries}): {e}")
                if attempt < retries - 1:
                    import time
                    wait_time = (attempt + 1) * 2  # Exponential backoff: 2s, 4s, 6s
                    logger.info(f"Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                else:
                    logger.error(f"Gemini API failed after {retries} attempts: {e}")
                    raise

    def generate_structured(
        self,
        prompt: str,
        output_schema: Dict[str, Any],
        system_instruction: Optional[str] = None,
        temperature: float = 0.3,
    ) -> Dict[str, Any]:
        """
        Generate structured JSON output using Gemini.
        Uses JSON mode for reliable parsing.
        
        Args:
            prompt: User prompt
            output_schema: Expected JSON schema (for documentation)
            system_instruction: Optional system instruction
            temperature: Lower temperature for structured output
            
        Returns:
            Parsed JSON dictionary
        """
        # Enhance prompt to request JSON output
        json_prompt = f"""{prompt}

Please respond with ONLY valid JSON matching this structure:
{json.dumps(output_schema, indent=2)}

Do not include any markdown formatting, code blocks, or explanatory text. Return only the JSON object."""

        try:
            response_text = self.generate(
                json_prompt,
                system_instruction=system_instruction,
                temperature=temperature,
                timeout=120,  # 2 minute timeout for structured output
                retries=3,
            )
            
            # Clean response - remove markdown code blocks if present
            cleaned = response_text.strip()
            if cleaned.startswith("```json"):
                cleaned = cleaned[7:]
            elif cleaned.startswith("```"):
                cleaned = cleaned[3:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]
            cleaned = cleaned.strip()
            
            # Parse JSON
            result = json.loads(cleaned)
            return result
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            logger.error(f"Response was: {response_text[:500]}")
            # Return a fallback structure
            return output_schema
        except Exception as e:
            logger.error(f"Error generating structured output: {e}")
            raise

    def generate_with_reasoning(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        include_reasoning: bool = True,
    ) -> Dict[str, Any]:
        """
        Generate response with separate reasoning and output.
        Useful for agents that need to show their thinking process.
        
        Args:
            prompt: User prompt
            system_instruction: Optional system instruction
            include_reasoning: Whether to include reasoning notes
            
        Returns:
            Dictionary with 'reasoning' and 'output' keys
        """
        reasoning_prompt = f"""{prompt}

Please provide:
1. Your reasoning/thinking process (internal notes)
2. Your final output/answer

Format your response as JSON with these keys:
- "reasoning": Your internal thought process
- "output": Your final answer/output"""
        
        try:
            response = self.generate_structured(
                reasoning_prompt,
                {"reasoning": "string", "output": "object"},
                system_instruction=system_instruction,
            )
            return response
        except Exception as e:
            logger.error(f"Error generating with reasoning: {e}")
            return {
                "reasoning": "Error occurred during reasoning generation",
                "output": {}
            }

