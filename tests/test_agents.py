import unittest
from unittest.mock import Mock, patch
import sys
import os
import json

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.agents.intake_agent import IntakeAgent
from src.agents.market_research_agent import MarketResearchAgent
from src.agents.competitor_agent import CompetitorAgent
from src.agents.product_architecture_agent import ProductArchitectureAgent
from src.agents.finance_agent import FinanceAgent
from src.agents.pitch_agent import PitchAgent
from src.agents.evaluator_agent import EvaluatorAgent
from src.core.session_manager import SessionManager
import src.agents.base_agent as base_agent


class TestAgents(unittest.TestCase):

    def setUp(self):
        self.session_manager = SessionManager()
        self.mock_model = Mock()
        self.struct_patch = patch.object(
            base_agent.BaseAgent,
            "generate_structured",
            side_effect=lambda *args, **kwargs: json.loads(
                json.dumps(kwargs.get("output_schema", {}))
            ),
        )
        self.text_patch = patch.object(
            base_agent.BaseAgent,
            "generate_text",
            return_value="Test summary",
        )
        self.struct_patch.start()
        self.text_patch.start()
        self.addCleanup(self.struct_patch.stop)
        self.addCleanup(self.text_patch.stop)

    def test_intake_agent(self):
        agent = IntakeAgent(self.session_manager, model=self.mock_model)
        result = agent.run("Test startup idea")
        
        self.assertIn("summary", result)
        self.assertIn("structured_output", result)
        self.assertIn("problem", result["structured_output"])

    def test_market_research_agent(self):
        agent = MarketResearchAgent(self.session_manager, model=self.mock_model)
        result = agent.run()
        
        self.assertIn("summary", result)
        self.assertIn("structured_output", result)
        self.assertIn("market_size", result["structured_output"])

    def test_competitor_agent(self):
        agent = CompetitorAgent(self.session_manager, model=self.mock_model)
        result = agent.run()
        
        self.assertIn("summary", result)
        self.assertIn("structured_output", result)
        self.assertIn("direct_competitors", result["structured_output"])

    def test_product_architecture_agent(self):
        agent = ProductArchitectureAgent(self.session_manager, model=self.mock_model)
        context = {"idea": "Test idea"}
        result = agent.run(context)
        
        self.assertIn("summary", result)
        self.assertIn("structured_output", result)
        self.assertIn("tech_stack", result["structured_output"])

    def test_finance_agent(self):
        agent = FinanceAgent(self.session_manager, model=self.mock_model)
        context = {"idea": "Test idea"}
        result = agent.run(context)
        
        self.assertIn("summary", result)
        self.assertIn("structured_output", result)
        self.assertIn("revenue_model", result["structured_output"])

    def test_pitch_agent(self):
        agent = PitchAgent(self.session_manager, model=self.mock_model)
        context = {"idea": "Test idea"}
        result = agent.run(context)
        
        self.assertIn("summary", result)
        self.assertIn("structured_output", result)
        self.assertIn("pitch_sections", result["structured_output"])

    def test_evaluator_agent(self):
        agent = EvaluatorAgent(self.session_manager, model=self.mock_model)
        pitch_output = {
            "structured_output": {
                "pitch_sections": {}
            }
        }
        result = agent.run(pitch_output)
        
        self.assertIn("summary", result)
        self.assertIn("structured_output", result)
        self.assertIn("score", result["structured_output"])


if __name__ == '__main__':
    unittest.main()

