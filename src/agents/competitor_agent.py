from typing import Dict, Any
import logging

from ..utils.gemini_client import GeminiClient

logger = logging.getLogger(__name__)

class CompetitorAgent:
    """
    Analyzes competitors and identifies competitive advantages.
    Uses Gemini for competitor analysis and can integrate search_tool for web research.
    """

    def __init__(self, session_manager):
        self.session = session_manager
        self.gemini = GeminiClient()
        from ..tools.search_tool import SearchTool
        self.search_tool = SearchTool()  # Will use config if available

    def run(self) -> Dict[str, Any]:
        logger.info("Running CompetitorAgent.")

        # Get context from session
        intake_data = self.session.get("intake")
        idea = self.session.get("idea", "")

        system_instruction = """You are a competitive intelligence analyst. Identify direct and indirect competitors, analyze their strengths/weaknesses, and identify competitive advantages and differentiation strategies."""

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
                    "market_share": "number (percentage)"
                }
            ],
            "indirect_competitors": ["array of strings"],
            "competitive_advantages": ["array of strings"],
            "differentiation_strategy": "string",
            "market_positioning": "string"
        }

        try:
            structured_output = self.gemini.generate_structured(
                prompt=prompt,
                output_schema=output_schema,
                system_instruction=system_instruction,
                temperature=0.6,
            )

            competitor_count = len(structured_output.get("direct_competitors", []))
            summary = f"Competitive analysis completed. Identified {competitor_count} direct competitors and {len(structured_output.get('indirect_competitors', []))} indirect competitors."

            result = {
                "summary": summary,
                "structured_output": structured_output,
                "reasoning_notes": "Competitor analysis completed using Gemini model",
                "next_action": "run_product_architecture_agent"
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
                    "market_positioning": "Error"
                },
                "reasoning_notes": f"Error: {str(e)}",
                "next_action": "error"
            }

