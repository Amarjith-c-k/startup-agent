from typing import Dict, Any, Optional, Sequence
import logging
import json

from .base_agent import BaseAgent
from ..utils.llm_factory import get_gemini_model

logger = logging.getLogger(__name__)


class ProductArchitectureAgent(BaseAgent):
    """
    Designs the product architecture, tech stack, and core features.
    Uses Gemini (via google-adk) to create comprehensive technical architecture.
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
            name="ProductArchitectureAgent",
            instruction="You are a senior technical architect focused on scalable, secure, and modern systems.",
            model=model or get_gemini_model(),
            tools=tools,
        )
        self._session = session_manager

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        logger.info("Running ProductArchitectureAgent.")

        intake_data = self._session.get("intake")
        market_data = self._session.get("market_research")
        competitor_data = self._session.get("competitors")

        prompt = f"""Based on this startup context:

Intake: {json.dumps(intake_data, indent=2) if intake_data else 'N/A'}
Market Research: {json.dumps(market_data, indent=2) if market_data else 'N/A'}
Competitors: {json.dumps(competitor_data, indent=2) if competitor_data else 'N/A'}

Design a comprehensive product architecture:
1. Recommend a modern tech stack (frontend, backend, database, infrastructure)
2. List 5-7 core features that should be built
3. Describe the high-level architecture
4. Consider scalability requirements
5. Address security considerations

Be specific with technology choices and justify them."""

        output_schema = {
            "tech_stack": {
                "frontend": "string",
                "backend": "string",
                "database": "string",
                "infrastructure": "string",
            },
            "core_features": ["array of strings"],
            "architecture_diagram": "string (text description)",
            "scalability_considerations": ["array of strings"],
            "security_considerations": ["array of strings"],
        }

        try:
            structured_output = self.generate_structured(
                prompt=prompt,
                output_schema=output_schema,
                temperature=0.7,
            )

            summary = (
                "Product architecture designed. Tech stack: "
                f"{structured_output.get('tech_stack', {}).get('frontend', 'N/A')} + "
                f"{structured_output.get('tech_stack', {}).get('backend', 'N/A')}, "
                f"{len(structured_output.get('core_features', []))} core features identified."
            )

            result = {
                "summary": summary,
                "structured_output": structured_output,
                "reasoning_notes": "Architecture design completed using Gemini model",
                "next_action": "run_finance_agent",
            }

            logger.info("ProductArchitectureAgent completed successfully")
            return result

        except Exception as e:
            logger.error(f"ProductArchitectureAgent error: {e}")
            return {
                "summary": "Error designing product architecture",
                "structured_output": {
                    "tech_stack": {
                        "frontend": "Error",
                        "backend": "Error",
                        "database": "Error",
                        "infrastructure": "Error",
                    },
                    "core_features": [],
                    "architecture_diagram": "Error",
                    "scalability_considerations": [],
                    "security_considerations": [],
                },
                "reasoning_notes": f"Error: {str(e)}",
                "next_action": "error",
            }

