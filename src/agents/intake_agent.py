from typing import Dict, Any, Optional, Sequence
import logging

from .base_agent import BaseAgent
from ..utils.llm_factory import get_gemini_model

logger = logging.getLogger(__name__)


class IntakeAgent(BaseAgent):
    """
    Normalizes raw user idea into a structured startup spec.
    Uses Gemini (via google-adk) to extract and structure the startup idea.
    """

    def __init__(
        self,
        session_manager,
        *,
        model=None,
        session_service=None,
        memory_service=None,
        tools: Optional[Sequence[Any]] = None,
    ):
        super().__init__(
            name="IntakeAgent",
            instruction="You are an expert startup consultant. Analyze raw startup ideas and extract structured information.",
            model=model or get_gemini_model(),
            tools=tools,
        )
        self._session = session_manager

    def run(self, user_idea: str) -> Dict[str, Any]:
        logger.info("Running IntakeAgent.")

        prompt = f"""Analyze this startup idea and extract structured information:

"{user_idea}"

Extract:
1. The core problem being solved
2. The proposed solution
3. Target users/customers (list)
4. Industry/sector
5. Any constraints or limitations mentioned
6. Open questions that need to be answered

Provide a comprehensive analysis."""

        output_schema = {
            "problem": "string",
            "solution": "string",
            "target_users": ["array of strings"],
            "industry": "string",
            "constraints": ["array of strings"],
            "open_questions": ["array of strings"],
        }

        try:
            structured_output = self.generate_structured(
                prompt=prompt,
                output_schema=output_schema,
                temperature=0.7,
            )

            summary_prompt = f"""Based on this structured analysis:
{structured_output}

Provide a brief 2-3 sentence summary of what was extracted from the startup idea."""

            summary = self.generate_text(
                summary_prompt,
                temperature=0.5,
            )

            result = {
                "summary": summary.strip(),
                "structured_output": structured_output,
                "reasoning_notes": "Analysis completed using Gemini model",
                "next_action": "run_market_and_competitor_agents",
            }

            logger.info("IntakeAgent completed successfully")
            return result

        except Exception as e:
            logger.error(f"IntakeAgent error: {e}")
            return {
                "summary": "Error processing idea. Please try again.",
                "structured_output": {
                    "problem": "Error",
                    "solution": "Error",
                    "target_users": [],
                    "industry": "Unknown",
                    "constraints": [],
                    "open_questions": [],
                },
                "reasoning_notes": f"Error: {str(e)}",
                "next_action": "error",
            }
