import json
import os
from typing import Dict, Any, Optional, List
import logging
from datetime import datetime

try:
    from google.adk.memory import InMemoryMemoryService
    from google.adk.tools import load_memory, preload_memory
except ImportError:  # pragma: no cover - ADK installed via requirements
    InMemoryMemoryService = None  # type: ignore
    load_memory = None  # type: ignore
    preload_memory = None  # type: ignore

logger = logging.getLogger(__name__)

class MemoryStore:
    """
    Handles persistence of session state and exposes google-adk memory tooling.
    Persists data locally while mirroring into ADK's InMemoryMemoryService when available.
    """

    def __init__(self, storage_path: Optional[str] = None):
        if storage_path is None:
            # Default to local storage in output directory
            from ..config import OUTPUT_DIR
            storage_path = os.path.join(OUTPUT_DIR, "sessions")
        
        self.storage_path = storage_path
        os.makedirs(self.storage_path, exist_ok=True)
        self.memory_service = InMemoryMemoryService() if InMemoryMemoryService else None

    def save_session(self, session_id: str, state: Dict[str, Any]) -> str:
        """
        Saves session state to storage.
        
        Args:
            session_id: Unique session identifier
            state: Session state dictionary
            
        Returns:
            Path to saved file
        """
        filepath = os.path.join(self.storage_path, f"{session_id}.json")
        
        # Add metadata
        state_with_metadata = {
            "session_id": session_id,
            "saved_at": datetime.now().isoformat(),
            "state": state
        }
        
        logger.info(f"Saving session {session_id} to {filepath}")
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(state_with_metadata, f, indent=2, ensure_ascii=False)

        self._persist_memory(session_id, state)
        
        return filepath

    def load_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Loads session state from storage.
        
        Args:
            session_id: Unique session identifier
            
        Returns:
            Session state dictionary or None if not found
        """
        filepath = os.path.join(self.storage_path, f"{session_id}.json")
        
        if not os.path.exists(filepath):
            logger.warning(f"Session {session_id} not found")
            return None
        
        logger.info(f"Loading session {session_id} from {filepath}")
        
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        session_state = data.get("state")
        if session_state:
            self._persist_memory(session_id, session_state)
        return session_state

    def list_sessions(self) -> list[str]:
        """
        Lists all saved session IDs.
        
        Returns:
            List of session IDs
        """
        if not os.path.exists(self.storage_path):
            return []
        
        sessions = []
        for filename in os.listdir(self.storage_path):
            if filename.endswith('.json'):
                session_id = filename[:-5]  # Remove .json extension
                sessions.append(session_id)
        
        return sessions

    def delete_session(self, session_id: str) -> bool:
        """
        Deletes a session from storage.
        
        Args:
            session_id: Unique session identifier
            
        Returns:
            True if deleted, False if not found
        """
        filepath = os.path.join(self.storage_path, f"{session_id}.json")
        
        if not os.path.exists(filepath):
            logger.warning(f"Session {session_id} not found for deletion")
            return False
        
        logger.info(f"Deleting session {session_id}")
        os.remove(filepath)
        return True

    def adk_memory_tools(self) -> List:
        """
        Returns ADK memory tool callables that agents can register.
        If google-adk is not available yet, returns an empty list.
        """
        tools = []
        if load_memory:
            tools.append(load_memory)
        if preload_memory:
            tools.append(preload_memory)
        return tools

    # Internal helpers -----------------------------------------------------
    def _persist_memory(self, session_id: str, state: Dict[str, Any]) -> None:
        if not self.memory_service:
            return
        try:
            self.memory_service.save(
                session_id=session_id,
                data=state,
            )
        except TypeError:
            self.memory_service.save(session_id, state)
        except AttributeError:
            # Older ADK versions expose set/delete helpers instead of save.
            try:
                self.memory_service.store(session_id, state)
            except Exception:
                logger.debug("Unable to persist state into ADK memory service", exc_info=True)

