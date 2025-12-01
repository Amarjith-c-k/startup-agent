from typing import Dict, Any, Optional, Sequence
import logging
import json

from .base_agent import BaseAgent
from ..utils.llm_factory import get_gemini_model
from ..tools.compute_tool import ComputeTool

logger = logging.getLogger(__name__)


class FinanceAgent(BaseAgent):
    """
    Creates financial models, projections, and unit economics.
    Uses Gemini (via google-adk) for modeling and ComputeTool for calculations.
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
            name="FinanceAgent",
            instruction="You are a financial modeling expert focusing on realistic projections, pricing, and unit economics.",
            model=model or get_gemini_model(),
            tools=tools,
        )
        self._session = session_manager
        self._compute_tool = ComputeTool()

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        logger.info("Running FinanceAgent.")

        intake_data = self._session.get("intake")
        market_data = self._session.get("market_research")
        product_data = self._session.get("product_architecture")

        prompt = f"""Based on this startup context:

Intake: {json.dumps(intake_data, indent=2) if intake_data else 'N/A'}
Market Research: {json.dumps(market_data, indent=2) if market_data else 'N/A'}
Product Architecture: {json.dumps(product_data, indent=2) if product_data else 'N/A'}

Create a comprehensive financial model:
1. Define revenue model (subscription, transaction, etc.)
2. Design pricing strategy with 2-3 tiers
3. Estimate unit economics (CAC, LTV, LTV:CAC ratio)
4. Project financials for years 1-3 (revenue, expenses, profit)
5. Estimate funding requirements (seed, Series A)

Use realistic numbers based on the market size and business model."""

        output_schema = {
            "revenue_model": "string",
            "pricing_strategy": {
                "tier_1": {"price": "number (USD)", "features": ["array of strings"]},
                "tier_2": {"price": "number (USD)", "features": ["array of strings"]},
                "tier_3": {"price": "number (USD)", "features": ["array of strings"]},
            },
            "unit_economics": {
                "cac": "number (USD)",
                "ltv": "number (USD)",
                "ltv_cac_ratio": "number",
            },
            "financial_projections": {
                "year_1": {
                    "revenue": "number (USD)",
                    "expenses": "number (USD)",
                    "profit": "number (USD)",
                },
                "year_2": {
                    "revenue": "number (USD)",
                    "expenses": "number (USD)",
                    "profit": "number (USD)",
                },
                "year_3": {
                    "revenue": "number (USD)",
                    "expenses": "number (USD)",
                    "profit": "number (USD)",
                },
            },
            "funding_requirements": {
                "seed": "number (USD)",
                "series_a": "number (USD)",
            },
        }

        try:
            structured_output = self.generate_structured(
                prompt=prompt,
                output_schema=output_schema,
                temperature=0.5,
            )

            unit_econ = structured_output.get("unit_economics", {})
            if unit_econ.get("cac") and unit_econ.get("ltv"):
                validated_econ = self._compute_tool.calculate_unit_economics(
                    cac=unit_econ.get("cac", 0),
                    ltv=unit_econ.get("ltv", 0),
                    churn_rate=0.05,
                    gross_margin=0.8,
                )
                structured_output["unit_economics"]["ltv_cac_ratio"] = validated_econ.get(
                    "ltv_cac_ratio", 0
                )

            ltv_cac_ratio = structured_output.get("unit_economics", {}).get(
                "ltv_cac_ratio", 0
            )
            try:
                ltv_cac_ratio = float(ltv_cac_ratio) if ltv_cac_ratio else 0
            except (ValueError, TypeError):
                ltv_cac_ratio = 0

            summary = (
                f"Financial model generated. Revenue model: "
                f"{structured_output.get('revenue_model', 'N/A')}, "
                f"LTV:CAC ratio: {ltv_cac_ratio:.2f}"
            )

            result = {
                "summary": summary,
                "structured_output": structured_output,
                "reasoning_notes": "Financial modeling completed using Gemini model with compute tool validation",
                "next_action": "run_pitch_agent",
            }

            logger.info("FinanceAgent completed successfully")
            return result

        except Exception as e:
            logger.error(f"FinanceAgent error: {e}")
            return {
                "summary": "Error generating financial model",
                "structured_output": {
                    "revenue_model": "Error",
                    "pricing_strategy": {},
                    "unit_economics": {"cac": 0, "ltv": 0, "ltv_cac_ratio": 0},
                    "financial_projections": {},
                    "funding_requirements": {"seed": 0, "series_a": 0},
                },
                "reasoning_notes": f"Error: {str(e)}",
                "next_action": "error",
            }

