from typing import Any, Dict
import uuid

class SessionManager:
    """
    Handles session state & memory for one run of the multi-agent system.
    In a real system, this could be backed by a DB or long-term memory store.
    """

    def __init__(self):
        self.session_id = str(uuid.uuid4())
        self.state: Dict[str, Any] = {
            "session_id": self.session_id,
            "idea": None,
            "intake": None,
            "market_research": None,
            "competitors": None,
            "product_architecture": None,
            "finance": None,
            "pitch": None,
            "evaluation": None,
            "refinement_rounds": 0,
        }

    def update(self, key: str, value: Any) -> None:
        self.state[key] = value

    def get(self, key: str, default=None) -> Any:
        return self.state.get(key, default)

    def full_state(self) -> Dict[str, Any]:
        return self.state
