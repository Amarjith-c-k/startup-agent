from typing import Dict, Any
import logging
import json

from ..utils.gemini_client import GeminiClient

logger = logging.getLogger(__name__)

class EvaluatorAgent:
    """
    Evaluates the pitch quality and provides scoring + refinement suggestions.
    Uses Gemini to critically evaluate the pitch and provide actionable feedback.
    """

    def __init__(self, session_manager):
        self.session = session_manager
        self.gemini = GeminiClient()

    def run(self, pitch_output: Dict[str, Any]) -> Dict[str, Any]:
        logger.info("Running EvaluatorAgent.")

        # Get all context for comprehensive evaluation
        intake_data = self.session.get("intake")
        market_data = self.session.get("market_research")
        competitor_data = self.session.get("competitors")
        product_data = self.session.get("product_architecture")
        finance_data = self.session.get("finance")

        system_instruction = """You are an expert startup evaluator and investor. Critically evaluate startup pitches based on problem clarity, solution viability, market opportunity, business model strength, and pitch quality. Provide specific, actionable feedback."""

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
                "pitch_quality": "number (0-100)"
            },
            "strengths": ["array of strings"],
            "weaknesses": ["array of strings"],
            "refinement_plan": [
                {
                    "agent": "string (agent name)",
                    "action": "string (specific action)",
                    "priority": "string (high/medium/low)"
                }
            ],
            "recommendations": ["array of strings"]
        }

        try:
            structured_output = self.gemini.generate_structured(
                prompt=prompt,
                output_schema=output_schema,
                system_instruction=system_instruction,
                temperature=0.4,  # Lower temperature for consistent evaluation
            )

            # Safely convert score to number
            score = structured_output.get("score", 0)
            try:
                score = float(score) if score else 0
            except (ValueError, TypeError):
                score = 0
            
            summary = f"Evaluated pitch with score: {int(score)}/100. Strengths: {len(structured_output.get('strengths', []))}, Weaknesses: {len(structured_output.get('weaknesses', []))}"

            result = {
                "summary": summary,
                "structured_output": structured_output,
                "reasoning_notes": "Evaluation completed using Gemini model with comprehensive analysis",
                "next_action": "refine_if_needed"
            }

            logger.info(f"EvaluatorAgent completed. Score: {score}/100")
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
                    "recommendations": []
                },
                "reasoning_notes": f"Error: {str(e)}",
                "next_action": "error"
            }

