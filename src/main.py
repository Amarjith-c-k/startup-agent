import logging
from logging import getLogger

from .logging_config import setup_logging
from .core.session_manager import SessionManager
from .core.orchestrator_agent import OrchestratorAgent
from .memory.memory_store import MemoryStore
from .utils.llm_factory import get_gemini_model

logger = getLogger(__name__)

def get_multiline_input(prompt: str) -> str:
    """
    Get multi-line input from user.
    User can paste multiple lines. Press Enter on an empty line to finish.
    """
    print(prompt)
    print("(Paste your idea below. Press Enter on an empty line when done)\n")
    
    lines = []
    try:
        while True:
            line = input()
            if line == "" and lines:  # Empty line after content means done
                break
            elif line == "" and not lines:  # First line is empty, skip
                continue
            else:
                lines.append(line)
    except (EOFError, KeyboardInterrupt):
        # Ctrl+D (Unix) or Ctrl+Z (Windows) or Ctrl+C pressed
        if not lines:
            print("\n\nInput cancelled.")
            return ""
        # If we have some lines, use them
        pass
    
    return "\n".join(lines).strip()


def main():
    setup_logging()
    logger.info("Starting StartupForge...")

    # Get multi-line input from user
    user_idea = get_multiline_input("Describe your startup idea:")
    
    if not user_idea:
        print("No idea provided. Exiting.")
        return

    session_manager = SessionManager()
    memory_store = MemoryStore()
    model = get_gemini_model()
    orchestrator = OrchestratorAgent(
        session_manager=session_manager,
        memory_store=memory_store,
        model=model,
    )

    result = orchestrator.run_full_pipeline(user_idea=user_idea)

    logger.info("Pipeline finished.")
    print("\n=== StartupForge Result Summary ===")
    summary = result.get("summary", "No summary generated")
    print(summary)
    
    # Also show evaluation details if available
    if result.get("evaluation") and result["evaluation"].get("structured_output"):
        eval_data = result["evaluation"]["structured_output"]
        score = eval_data.get("score", 0)
        print(f"\n📊 Evaluation Score: {int(score)}/100")
        
        if eval_data.get("strengths"):
            print(f"\n✅ Strengths ({len(eval_data['strengths'])}):")
            for strength in eval_data["strengths"][:3]:
                print(f"   • {strength}")
        
        if eval_data.get("weaknesses"):
            print(f"\n⚠️  Areas for Improvement ({len(eval_data['weaknesses'])}):")
            for weakness in eval_data["weaknesses"][:3]:
                print(f"   • {weakness}")
    
    print(f"\n📁 Full results saved to: output/results.json")
    print(f"📄 Pitch deck saved to: output/pitch.md")

if __name__ == "__main__":
    main()
