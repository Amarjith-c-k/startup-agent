from __future__ import annotations

import logging
from typing import Any, Dict, Optional, Sequence

from .session_manager import SessionManager
from .evaluation_loop import EvaluationLoop
from ..agents.intake_agent import IntakeAgent
from ..agents.market_research_agent import MarketResearchAgent
from ..agents.competitor_agent import CompetitorAgent
from ..agents.product_architecture_agent import ProductArchitectureAgent
from ..agents.finance_agent import FinanceAgent
from ..agents.pitch_agent import PitchAgent
from ..agents.evaluator_agent import EvaluatorAgent
from ..memory.memory_store import MemoryStore
from ..utils.context_compaction import compact_context
from ..utils.llm_factory import get_gemini_model

try:
    from google.adk.runners import Runner
except ImportError:  # pragma: no cover
    Runner = None  # type: ignore

logger = logging.getLogger(__name__)
_NO_PAYLOAD = object()

class OrchestratorAgent:
    """
    Coordinates all sub-agents in a coherent pipeline.
    """

    def __init__(
        self,
        session_manager: SessionManager,
        *,
        memory_store: Optional[MemoryStore] = None,
        model=None,
    ):
        self.session = session_manager
        self.memory_store = memory_store or MemoryStore()
        self.model = model or get_gemini_model()

        shared_agent_kwargs = {
            "model": self.model,
            "tools": self.memory_store.adk_memory_tools(),
        }

        # Instantiate sub-agents
        self.intake_agent = IntakeAgent(self.session, **shared_agent_kwargs)
        self.market_agent = MarketResearchAgent(self.session, **shared_agent_kwargs)
        self.competitor_agent = CompetitorAgent(self.session, **shared_agent_kwargs)
        self.product_arch_agent = ProductArchitectureAgent(self.session, **shared_agent_kwargs)
        self.finance_agent = FinanceAgent(self.session, **shared_agent_kwargs)
        self.pitch_agent = PitchAgent(self.session, **shared_agent_kwargs)
        self.evaluator_agent = EvaluatorAgent(self.session, **shared_agent_kwargs)
        self.runner = self._build_runner()
        self._register_agents_with_runner()

        self.evaluation_loop = EvaluationLoop(
            session_manager=self.session,
            evaluator_agent=self.evaluator_agent,
            runner=self.runner,
        )

    def run_full_pipeline(self, user_idea: str) -> Dict[str, Any]:
        logger.info("Running full multi-agent pipeline.")
        self.session.update("idea", user_idea)

        try:
            # 1. Intake
            logger.info("Step 1/7: Intake Agent - Analyzing your idea...")
            intake_output = self._execute_agent(self.intake_agent, user_idea)
            self.session.update("intake", intake_output)

            # 2. Parallel stage: market + competitors
            # For now, run sequentially; later we can convert this to true parallel execution
            logger.info("Step 2/7: Market Research Agent - Analyzing market...")
            market_output = self._execute_agent(self.market_agent)
            self.session.update("market_research", market_output)

            logger.info("Step 3/7: Competitor Agent - Analyzing competitors...")
            competitor_output = self._execute_agent(self.competitor_agent)
            self.session.update("competitors", competitor_output)

            # Compact long context if needed
            compacted_context = compact_context(self.session.full_state())

            # 3. Product/Architecture
            logger.info("Step 4/7: Product Architecture Agent - Designing tech stack...")
            product_arch_output = self._execute_agent(self.product_arch_agent, compacted_context)
            self.session.update("product_architecture", product_arch_output)

            # 4. Finance
            logger.info("Step 5/7: Finance Agent - Creating financial model...")
            finance_output = self._execute_agent(self.finance_agent, compacted_context)
            self.session.update("finance", finance_output)

            # 5. Pitch
            logger.info("Step 6/7: Pitch Agent - Generating pitch deck...")
            pitch_output = self._execute_agent(self.pitch_agent, compacted_context)
            self.session.update("pitch", pitch_output)

            # 6. Evaluation loop (Mode 3: auto refine up to N, then ask)
            logger.info("Step 7/7: Evaluator Agent - Evaluating pitch...")
            final_state = self.evaluation_loop.run_with_refinement(pitch_output)

            # 7. Export results
            from ..tools.export_tool import ExportTool
            export_tool = ExportTool()
            
            # Export JSON results
            export_tool.export_json(final_state)
            
            # Export pitch markdown if available
            if final_state.get("pitch") and final_state["pitch"].get("structured_output"):
                pitch_md = final_state["pitch"]["structured_output"].get("pitch_markdown", "")
                if pitch_md:
                    export_tool.export_markdown(pitch_md)
            
            logger.info("Results exported to output/ directory")
            
            # Generate a final summary for display
            summary_parts = []
            
            # Get evaluation score if available
            if final_state.get("evaluation") and final_state["evaluation"].get("structured_output"):
                eval_score = final_state["evaluation"]["structured_output"].get("score", 0)
                summary_parts.append(f"Pitch Score: {int(eval_score)}/100")
            
            # Get pitch summary
            if final_state.get("pitch") and final_state["pitch"].get("summary"):
                summary_parts.append(f"Pitch: {final_state['pitch']['summary']}")
            
            # Get key metrics from pitch
            if final_state.get("pitch") and final_state["pitch"].get("structured_output"):
                key_metrics = final_state["pitch"]["structured_output"].get("key_metrics", [])
                if key_metrics:
                    summary_parts.append(f"Key Metrics: {', '.join(key_metrics[:3])}")
            
            # Create final summary
            if summary_parts:
                final_state["summary"] = " | ".join(summary_parts)
            else:
                final_state["summary"] = "Pipeline completed successfully. Check output/ directory for detailed results."

            return final_state
            
        except KeyboardInterrupt:
            logger.warning("Pipeline interrupted by user")
            print("\n\n⚠️  Pipeline interrupted. Partial results saved to output/ directory.")
            # Try to export partial results
            try:
                from ..tools.export_tool import ExportTool
                export_tool = ExportTool()
                partial_state = self.session.full_state()
                export_tool.export_json(partial_state)
                partial_state["summary"] = "Pipeline interrupted. Partial results available."
            except:
                pass
            return self.session.full_state()
        except Exception as e:
            logger.error(f"Pipeline error: {e}", exc_info=True)
            print(f"\n\n❌ Error occurred: {e}")
            print("Partial results saved to output/ directory.")
            # Try to export partial results
            try:
                from ..tools.export_tool import ExportTool
                export_tool = ExportTool()
                partial_state = self.session.full_state()
                export_tool.export_json(partial_state)
                partial_state["summary"] = f"Pipeline error: {str(e)}. Partial results available."
            except:
                pass
            return self.session.full_state()

    # ------------------------------------------------------------------
    def _build_runner(self):
        if not Runner or not self.session.session_service:
            return None
        try:
            return Runner(
                app_name="StartupForge",
                session_service=self.session.session_service,
                memory_service=getattr(self.memory_store, "memory_service", None),
            )
        except Exception as exc:  # pragma: no cover - defensive
            logger.warning("Unable to initialize ADK Runner. Falling back to manual mode. %s", exc)
            return None

    def _register_agents_with_runner(self) -> None:
        if not self.runner:
            return
        agents: Sequence[Any] = [
            self.intake_agent,
            self.market_agent,
            self.competitor_agent,
            self.product_arch_agent,
            self.finance_agent,
            self.pitch_agent,
            self.evaluator_agent,
        ]
        for agent in agents:
            try:
                self.runner.register_agent(agent)
            except AttributeError:
                # Older Runner versions don't require explicit registration.
                break
            except Exception as exc:
                logger.debug("Runner registration failed for %s: %s", getattr(agent, "name", agent), exc)
                break

    def _execute_agent(self, agent, payload=_NO_PAYLOAD):
        if self.runner:
            runner_payload = None if payload is _NO_PAYLOAD else payload
            try:
                return self.runner.run(agent=agent, payload=runner_payload)
            except AttributeError:
                return self.runner.run(agent, runner_payload)
            except Exception as exc:
                logger.warning("Runner execution failed for %s. Falling back. %s", getattr(agent, "name", agent), exc)

        if payload is _NO_PAYLOAD:
            return agent.run()
        return agent.run(payload)
