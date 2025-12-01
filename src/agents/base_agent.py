from __future__ import annotations

import json
import logging
from typing import Any, Dict, List, Optional, Sequence

from google.adk.agents import LlmAgent
from google.generativeai import GenerativeModel

from ..config import GEMINI_MODEL_NAME
from ..utils.llm_factory import get_gemini_model

logger = logging.getLogger(__name__)


class BaseAgent(LlmAgent):
    """
    Shared base class that brings google-adk's LlmAgent together with helper
    utilities that mirror the previous GeminiClient convenience methods.
    """

    def __init__(
        self,
        *,
        name: str,
        instruction: str,
        model: Optional[GenerativeModel] = None,
        session_service=None,
        memory_service=None,
        tools: Optional[Sequence[Any]] = None,
    ):
        model_client = model or get_gemini_model()
        model_name = getattr(model_client, "model_name", GEMINI_MODEL_NAME)

        super().__init__(
            name=name,
            model=model_name,
            instruction=instruction,
            tools=list(tools or []),
        )
        object.__setattr__(self, "_model_client", model_client)
        object.__setattr__(self, "_tools", list(tools or []))
        object.__setattr__(self, "_instruction", instruction)
        # Keep references for future use without touching the underlying pydantic model
        object.__setattr__(self, "_session_service", session_service)
        object.__setattr__(self, "_memory_service", memory_service)

    # ------------------------------------------------------------------
    # Helper methods inspired by the deprecated GeminiClient
    def generate_text(
        self,
        prompt: str,
        *,
        temperature: float = 0.7,
        max_output_tokens: int = 8192,
        system_instruction: Optional[str] = None,
        retries: int = 3,
    ) -> str:
        last_error: Optional[Exception] = None
        for attempt in range(retries):
            try:
                from google.generativeai import types as genai_old_types
                
                generation_config = genai_old_types.GenerationConfig(
                    temperature=temperature,
                    max_output_tokens=max_output_tokens,
                )
                sys_instruction = system_instruction or self._instruction
                
                # For the older google.generativeai API, we need to prepend system instruction to prompt
                # or create a model with system_instruction. Since we're reusing a shared model,
                # we'll prepend it to the prompt.
                full_prompt = prompt
                if sys_instruction:
                    full_prompt = f"System Instruction: {sys_instruction}\n\nUser Request: {prompt}"

                response = self._model_client.generate_content(
                    full_prompt,
                    generation_config=generation_config,
                )
                return getattr(response, "text", str(response))
            except Exception as exc:  # pragma: no cover - network errors
                last_error = exc
                logger.warning(
                    "Gemini generation failed for %s (attempt %s/%s): %s",
                    self.name,
                    attempt + 1,
                    retries,
                    exc,
                )
        raise RuntimeError(f"Gemini generation failed: {last_error}")

    def generate_structured(
        self,
        prompt: str,
        *,
        output_schema: Dict[str, Any],
        temperature: float = 0.3,
        system_instruction: Optional[str] = None,
        retries: int = 3,
    ) -> Dict[str, Any]:
        schema_prompt = f"""{prompt}

Please respond with ONLY valid JSON matching this structure:
{json.dumps(output_schema, indent=2)}

Do not include code fences or commentary."""

        response_text = self.generate_text(
            schema_prompt,
            temperature=temperature,
            system_instruction=system_instruction or self._instruction,
            retries=retries,
        )

        cleaned = response_text.strip()
        
        # Remove markdown code blocks
        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]
        elif cleaned.startswith("```"):
            cleaned = cleaned[3:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        cleaned = cleaned.strip()
        
        # Try to extract JSON object if there's extra text
        # Look for the first { and last } to extract JSON
        first_brace = cleaned.find("{")
        last_brace = cleaned.rfind("}")
        if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
            cleaned = cleaned[first_brace:last_brace + 1]

        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as e:
            logger.warning(
                "Failed to parse JSON output for %s: %s. Response preview: %s",
                self.name,
                e,
                cleaned[:200] if len(cleaned) > 200 else cleaned,
            )
            logger.debug("Full response text: %s", response_text)
            return output_schema

    def generate_with_reasoning(
        self,
        prompt: str,
        *,
        include_reasoning: bool = True,
        system_instruction: Optional[str] = None,
    ) -> Dict[str, Any]:
        if not include_reasoning:
            return {"reasoning": "", "output": self.generate_text(prompt)}

        reasoning_prompt = f"""{prompt}

Please provide:
1. Your reasoning/thinking process (internal notes)
2. Your final output/answer

Return JSON with keys "reasoning" and "output"."""

        return self.generate_structured(
            reasoning_prompt,
            output_schema={"reasoning": "string", "output": "object"},
            temperature=0.4,
            system_instruction=system_instruction or self._instruction,
        )

    # Convenience surface so agents can access tools if needed
    @property
    def tools(self) -> List[Any]:
        return list(self._tools)

