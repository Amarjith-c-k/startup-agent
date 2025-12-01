from typing import Dict, Any, Optional, Sequence
import logging
import json

from .base_agent import BaseAgent
from ..utils.llm_factory import get_gemini_model

logger = logging.getLogger(__name__)


class EvaluatorAgent(BaseAgent):
    """
    Evaluates the pitch quality and provides scoring + refinement suggestions.
    Uses Gemini (via google-adk) for evaluation.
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
            name="EvaluatorAgent",
            instruction="You are an expert startup evaluator assessing pitch quality, market viability, and investor readiness.",
            model=model or get_gemini_model(),
            tools=tools,
        )
        self._session = session_manager

    def run(self, pitch_output: Dict[str, Any]) -> Dict[str, Any]:
        logger.info("Running EvaluatorAgent.")

        intake_data = self._session.get("intake")
        market_data = self._session.get("market_research")
        competitor_data = self._session.get("competitors")
        product_data = self._session.get("product_architecture")
        finance_data = self._session.get("finance")

        prompt = f"""Evaluate this startup pitch comprehensively:

Pitch Content: {json.dumps(pitch_output, indent=2) if pitch_output else 'N/A'}
Supporting Context:
- Intake: {json.dumps(intake_data, indent=2) if intake_data else 'N/A'}
- Market Research: {json.dumps(market_data, indent=2) if market_data else 'N/A'}
- Competitors: {json.dumps(competitor_data, indent=2) if competitor_data else 'N/A'}
- Product Architecture: {json.dumps(product_data, indent=2) if product_data else 'N/A'}
- Finance: {json.dumps(finance_data, indent=2) if finance_data else 'N/A'}

Evaluate and provide:
1. Overall score (0-100)
2. Score breakdown by category (problem_clarity, solution_viability, market_opportunity, business_model, pitch_quality)
3. List of strengths (3-5 items)
4. List of weaknesses (3-5 items)
5. Refinement plan with specific actions and which agent should handle them
6. General recommendations

Be critical but constructive. Scores should reflect real investor standards."""

        output_schema = {
            "score": "number (0-100)",
            "score_breakdown": {
                "problem_clarity": "number (0-100)",
                "solution_viability": "number (0-100)",
                "market_opportunity": "number (0-100)",
                "business_model": "number (0-100)",
                "pitch_quality": "number (0-100)",
            },
            "strengths": ["array of strings"],
            "weaknesses": ["array of strings"],
            "refinement_plan": [
                {
                    "agent": "string (agent name)",
                    "action": "string (specific action)",
                    "priority": "string (high/medium/low)",
                }
            ],
            "recommendations": ["array of strings"],
        }

        try:
            structured_output = self.generate_structured(
                prompt=prompt,
                output_schema=output_schema,
                temperature=0.4,
            )

            score = structured_output.get("score", 0)
            try:
                score = float(score) if score else 0
            except (ValueError, TypeError):
                score = 0

            summary = (
                f"Evaluated pitch with score: {int(score)}/100. "
                f"Strengths: {len(structured_output.get('strengths', []))}, "
                f"Weaknesses: {len(structured_output.get('weaknesses', []))}"
            )

            result = {
                "summary": summary,
                "structured_output": structured_output,
                "reasoning_notes": "Evaluation completed using Gemini model with comprehensive analysis",
                "next_action": "refine_if_needed",
            }

            logger.info("EvaluatorAgent completed. Score: %s/100", score)
            return result

        except Exception as e:
            logger.error(f"EvaluatorAgent error: {e}")
            return {
                "summary": "Error evaluating pitch",
                "structured_output": {
                    "score": 0,
                    "score_breakdown": {},
                    "strengths": [],
                    "weaknesses": [],
                    "refinement_plan": [],
                    "recommendations": [],
                },
                "reasoning_notes": f"Error: {str(e)}",
                "next_action": "error",
            }

