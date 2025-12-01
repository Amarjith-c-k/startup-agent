from typing import Dict, Any, Optional, Sequence
import logging

from .base_agent import BaseAgent
from ..utils.llm_factory import get_gemini_model

logger = logging.getLogger(__name__)


class CompetitorAgent(BaseAgent):
    """
    Analyzes competitors and identifies competitive advantages.
    Uses Gemini (via google-adk) for competitor analysis and optional search tools.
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
            name="CompetitorAgent",
            instruction="You are a competitive intelligence analyst. Identify competitors and differentiation strategies.",
            model=model or get_gemini_model(),
            tools=tools,
        )
        self._session = session_manager
        from ..tools.search_tool import SearchTool

        self._search_tool = SearchTool()

    def run(self) -> Dict[str, Any]:
        logger.info("Running CompetitorAgent.")

        intake_data = self._session.get("intake")
        idea = self._session.get("idea", "")

        prompt = f"""Based on this startup idea and intake analysis:

Idea: {idea}
Intake Analysis: {intake_data}

Conduct competitive analysis:
1. Identify 3-5 direct competitors (companies solving the same problem)
2. Identify 2-3 indirect competitors (alternative solutions)
3. For each direct competitor, list their strengths and weaknesses
4. Identify competitive advantages this startup has
5. Develop a differentiation strategy
6. Define market positioning

Be thorough and realistic."""

        output_schema = {
            "direct_competitors": [
                {
                    "name": "string",
                    "strengths": ["array of strings"],
                    "weaknesses": ["array of strings"],
                    "market_share": "number (percentage)",
                }
            ],
            "indirect_competitors": ["array of strings"],
            "competitive_advantages": ["array of strings"],
            "differentiation_strategy": "string",
            "market_positioning": "string",
        }

        try:
            structured_output = self.generate_structured(
                prompt=prompt,
                output_schema=output_schema,
                temperature=0.6,
            )

            competitor_count = len(structured_output.get("direct_competitors", []))
            summary = (
                "Competitive analysis completed. Identified "
                f"{competitor_count} direct competitors and "
                f"{len(structured_output.get('indirect_competitors', []))} "
                "indirect competitors."
            )

            result = {
                "summary": summary,
                "structured_output": structured_output,
                "reasoning_notes": "Competitor analysis completed using Gemini model",
                "next_action": "run_product_architecture_agent",
            }

            logger.info("CompetitorAgent completed successfully")
            return result

        except Exception as e:
            logger.error(f"CompetitorAgent error: {e}")
            return {
                "summary": "Error analyzing competitors",
                "structured_output": {
                    "direct_competitors": [],
                    "indirect_competitors": [],
                    "competitive_advantages": [],
                    "differentiation_strategy": "Error",
                    "market_positioning": "Error",
                },
                "reasoning_notes": f"Error: {str(e)}",
                "next_action": "error",
            }

