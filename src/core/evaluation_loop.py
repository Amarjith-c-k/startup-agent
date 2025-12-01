import logging
from typing import Dict, Any, Optional

from .session_manager import SessionManager
from ..agents.evaluator_agent import EvaluatorAgent
from ..config import EVAL_SCORE_THRESHOLD, MAX_AUTO_REFINEMENT_LOOPS

logger = logging.getLogger(__name__)

class EvaluationLoop:
    """
    Handles auto-refinement loop:
    - Auto-refine up to MAX_AUTO_REFINEMENT_LOOPS if below threshold.
    - Then asks user if they want more refinement.
    """

    def __init__(
        self,
        session_manager: SessionManager,
        evaluator_agent: EvaluatorAgent,
        runner: Optional[Any] = None,
    ):
        self.session = session_manager
        self.evaluator_agent = evaluator_agent
        self.runner = runner

    def run_with_refinement(self, current_output: Dict[str, Any]) -> Dict[str, Any]:
        auto_rounds = 0

        while True:
            eval_result = self._run_evaluator(current_output)
            self.session.update("evaluation", eval_result)

            score = eval_result.get("structured_output", {}).get("score", 0)
            logger.info(f"Evaluator score: {score}")

            if score >= EVAL_SCORE_THRESHOLD:
                logger.info("Score above threshold, finalizing.")
                break

            if auto_rounds < MAX_AUTO_REFINEMENT_LOOPS:
                auto_rounds += 1
                self.session.update("refinement_rounds", auto_rounds)
                logger.info(f"Auto refinement round {auto_rounds}")

                # Ask evaluator what to refine and which agent(s) to rerun
                next_actions = eval_result.get("structured_output", {}).get("refinement_plan", [])
                # For now, just log them; you can implement more detailed logic later
                logger.debug(f"Refinement plan: {next_actions}")
                # TODO: implement actual refinement (re-run specific agents with new instructions)
                # For hackathon MVP, you can keep this simple: adjust prompts and re-run pitch agent
                break  # TEMP: stop after eval for MVP
            else:
                # Ask user whether to continue manual refinement
                user_choice = input("Score is low. Do you want another refinement pass? (y/n): ").strip().lower()
                if user_choice != "y":
                    logger.info("User chose to stop refinement.")
                    break
                else:
                    logger.info("User requested another refinement round.")
                    # TODO: implement user-guided refinement step
                    break  # TEMP: stop after this for MVP

        return self.session.full_state()

    def _run_evaluator(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        if self.runner:
            try:
                return self.runner.run(agent=self.evaluator_agent, payload=payload)
            except AttributeError:
                return self.runner.run(self.evaluator_agent, payload)
            except Exception as exc:
                logger.warning("Runner evaluation failed, falling back to direct call: %s", exc)
        return self.evaluator_agent.run(payload)
