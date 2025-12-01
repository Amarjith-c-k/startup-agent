from typing import Dict, Any, Optional, Sequence
import logging

from .base_agent import BaseAgent
from ..utils.llm_factory import get_gemini_model

logger = logging.getLogger(__name__)


class MarketResearchAgent(BaseAgent):
    """
    Conducts market research and analyzes market size, trends, and opportunities.
    Uses Gemini (via google-adk) for market analysis and can integrate SearchTool.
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
            name="MarketResearchAgent",
            instruction="You are a market research analyst. Analyze market opportunities, size, trends, and insights.",
            model=model or get_gemini_model(),
            tools=tools,
        )
        self._session = session_manager
        from ..tools.search_tool import SearchTool

        self._search_tool = SearchTool()

    def run(self) -> Dict[str, Any]:
        logger.info("Running MarketResearchAgent.")

        intake_data = self._session.get("intake")
        idea = self._session.get("idea", "")

        prompt = f"""Based on this startup idea and intake analysis:

Idea: {idea}
Intake Analysis: {intake_data}

Conduct comprehensive market research:
1. Estimate Total Addressable Market (TAM), Serviceable Addressable Market (SAM), and Serviceable Obtainable Market (SOM) in USD
2. Identify current market trends (3-5 key trends)
3. Estimate market growth rate (percentage)
4. Provide key insights about the market opportunity
5. Identify market segments

Be realistic and data-driven in your estimates."""

        output_schema = {
            "market_size": {
                "tam": "number (USD)",
                "sam": "number (USD)",
                "som": "number (USD)",
            },
            "market_trends": ["array of strings"],
            "growth_rate": "number (percentage)",
            "key_insights": ["array of strings"],
            "market_segments": ["array of strings"],
        }

        try:
            structured_output = self.generate_structured(
                prompt=prompt,
                output_schema=output_schema,
                temperature=0.6,
            )

            tam = structured_output.get("market_size", {}).get("tam", 0)
            growth_rate = structured_output.get("growth_rate", 0)

            try:
                tam = float(tam) if tam else 0
            except (ValueError, TypeError):
                tam = 0

            try:
                growth_rate = float(growth_rate) if growth_rate else 0
            except (ValueError, TypeError):
                growth_rate = 0

            summary = f"Market research completed. TAM: ${tam:,.0f}, Growth Rate: {growth_rate:.1f}%"

            result = {
                "summary": summary,
                "structured_output": structured_output,
                "reasoning_notes": "Market analysis completed using Gemini model",
                "next_action": "run_competitor_agent",
            }

            logger.info("MarketResearchAgent completed successfully")
            return result

        except Exception as e:
            logger.error(f"MarketResearchAgent error: {e}")
            return {
                "summary": "Error conducting market research",
                "structured_output": {
                    "market_size": {"tam": 0, "sam": 0, "som": 0},
                    "market_trends": [],
                    "growth_rate": 0,
                    "key_insights": [],
                    "market_segments": [],
                },
                "reasoning_notes": f"Error: {str(e)}",
                "next_action": "error",
            }

