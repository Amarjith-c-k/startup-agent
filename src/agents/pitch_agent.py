from typing import Dict, Any
import logging
import json

from ..utils.gemini_client import GeminiClient
from ..utils.formatting import format_pitch_section

logger = logging.getLogger(__name__)

class PitchAgent:
    """
    Generates the final pitch deck content in markdown format.
    Uses Gemini to synthesize all previous agent outputs into a compelling pitch.
    """

    def __init__(self, session_manager):
        self.session = session_manager
        self.gemini = GeminiClient()

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        logger.info("Running PitchAgent.")

        # Get all context from session
        intake_data = self.session.get("intake")
        market_data = self.session.get("market_research")
        competitor_data = self.session.get("competitors")
        product_data = self.session.get("product_architecture")
        finance_data = self.session.get("finance")

        system_instruction = """You are an expert pitch deck writer. Create compelling, investor-ready pitch content that synthesizes all the research and analysis. Write in a clear, persuasive style suitable for VCs and investors."""

        prompt = f"""Based on all this startup research and analysis:

Intake: {json.dumps(intake_data, indent=2) if intake_data else 'N/A'}
Market Research: {json.dumps(market_data, indent=2) if market_data else 'N/A'}
Competitors: {json.dumps(competitor_data, indent=2) if competitor_data else 'N/A'}
Product Architecture: {json.dumps(product_data, indent=2) if product_data else 'N/A'}
Finance: {json.dumps(finance_data, indent=2) if finance_data else 'N/A'}

Create a comprehensive pitch deck with these sections:
1. Problem - Clear problem statement
2. Solution - How the startup solves it
3. Market Opportunity - Market size and opportunity
4. Business Model - How it makes money
5. Traction - Current progress (if any) or go-to-market plan
6. Team - Team composition (placeholder if not provided)
7. Ask - What funding/partnership is needed

Also identify 3-5 key metrics to highlight.
Write compelling, investor-ready content for each section."""

        output_schema = {
            "pitch_sections": {
                "problem": "string",
                "solution": "string",
                "market_opportunity": "string",
                "business_model": "string",
                "traction": "string",
                "team": "string",
                "ask": "string"
            },
            "key_metrics": ["array of strings"],
            "call_to_action": "string"
        }

        try:
            structured_output = self.gemini.generate_structured(
                prompt=prompt,
                output_schema=output_schema,
                system_instruction=system_instruction,
                temperature=0.8,  # Higher creativity for pitch writing
            )

            # Generate markdown version
            pitch_sections = structured_output.get("pitch_sections", {})
            markdown_parts = ["# Startup Pitch\n"]
            
            for section_name, content in pitch_sections.items():
                markdown_parts.append(format_pitch_section(section_name, content))
            
            # Add key metrics
            if structured_output.get("key_metrics"):
                markdown_parts.append("## Key Metrics\n\n")
                for metric in structured_output["key_metrics"]:
                    markdown_parts.append(f"- {metric}\n")
                markdown_parts.append("\n")
            
            # Add CTA
            if structured_output.get("call_to_action"):
                markdown_parts.append(f"## Call to Action\n\n{structured_output['call_to_action']}\n")
            
            pitch_markdown = "".join(markdown_parts)
            structured_output["pitch_markdown"] = pitch_markdown

            summary = "Comprehensive pitch deck generated with all sections and markdown format."

            result = {
                "summary": summary,
                "structured_output": structured_output,
                "reasoning_notes": "Pitch deck generation completed using Gemini model",
                "next_action": "run_evaluator_agent"
            }

            logger.info("PitchAgent completed successfully")
            return result

        except Exception as e:
            logger.error(f"PitchAgent error: {e}")
            return {
                "summary": "Error generating pitch deck",
                "structured_output": {
                    "pitch_sections": {},
                    "pitch_markdown": "# Error\n\nFailed to generate pitch content.",
                    "key_metrics": [],
                    "call_to_action": "Error"
                },
                "reasoning_notes": f"Error: {str(e)}",
                "next_action": "error"
            }

