import unittest
import sys
import os
from unittest.mock import Mock

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.core.session_manager import SessionManager
from src.core.orchestrator_agent import OrchestratorAgent
from src.core.evaluation_loop import EvaluationLoop
from src.agents.evaluator_agent import EvaluatorAgent
from src.memory.memory_store import MemoryStore


class TestPipeline(unittest.TestCase):

    def setUp(self):
        self.session_manager = SessionManager()
        self.mock_model = Mock()
        self.memory_store = MemoryStore()

    def test_session_manager(self):
        state = self.session_manager.full_state()
        self.assertIsNotNone(self.session_manager.session_id)
        self.assertIn("session_id", state)
        
        self.session_manager.update("test_key", "test_value")
        self.assertEqual(self.session_manager.get("test_key"), "test_value")

    def test_orchestrator_initialization(self):
        orchestrator = OrchestratorAgent(
            self.session_manager,
            memory_store=self.memory_store,
            model=self.mock_model,
        )
        
        self.assertIsNotNone(orchestrator.intake_agent)
        self.assertIsNotNone(orchestrator.market_agent)
        self.assertIsNotNone(orchestrator.competitor_agent)
        self.assertIsNotNone(orchestrator.product_arch_agent)
        self.assertIsNotNone(orchestrator.finance_agent)
        self.assertIsNotNone(orchestrator.pitch_agent)
        self.assertIsNotNone(orchestrator.evaluator_agent)

    def test_evaluation_loop_initialization(self):
        evaluator_agent = EvaluatorAgent(self.session_manager, model=self.mock_model)
        evaluation_loop = EvaluationLoop(
            session_manager=self.session_manager,
            evaluator_agent=evaluator_agent
        )
        
        self.assertIsNotNone(evaluation_loop.session)
        self.assertIsNotNone(evaluation_loop.evaluator_agent)

    def test_full_pipeline_structure(self):
        """Test that the pipeline can be initialized and basic structure works."""
        orchestrator = OrchestratorAgent(
            self.session_manager,
            memory_store=self.memory_store,
            model=self.mock_model,
        )
        
        # Test that all agents are properly initialized
        agents = [
            orchestrator.intake_agent,
            orchestrator.market_agent,
            orchestrator.competitor_agent,
            orchestrator.product_arch_agent,
            orchestrator.finance_agent,
            orchestrator.pitch_agent,
            orchestrator.evaluator_agent
        ]
        
        for agent in agents:
            self.assertIsNotNone(agent)


if __name__ == '__main__':
    unittest.main()

