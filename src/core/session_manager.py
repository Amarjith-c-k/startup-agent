from __future__ import annotations

from typing import Any, Dict
import uuid
import logging

try:
    from google.adk.sessions import InMemorySessionService
except ImportError:  # pragma: no cover - ADK should be installed via requirements
    InMemorySessionService = None  # type: ignore

logger = logging.getLogger(__name__)

class SessionManager:
    """
    Thin wrapper around google-adk's InMemorySessionService so the rest of the
    codebase can keep using the previous SessionManager API while gaining ADK
    session compatibility.
    """

    def __init__(self):
        self.session_id = str(uuid.uuid4())
        self._state: Dict[str, Any] = self._initial_state()
        self._state["session_id"] = self.session_id
        self.session_service = InMemorySessionService() if InMemorySessionService else None

        # When ADK is available, persist the initial state in the session service.
        self._create_session()

    @staticmethod
    def _initial_state() -> Dict[str, Any]:
        return {
            "session_id": None,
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
        self._state[key] = value
        self._persist_state()

    def get(self, key: str, default=None) -> Any:
        session = self._get_session_state()
        if session is not None:
            return session.get(key, default)
        return self._state.get(key, default)

    def full_state(self) -> Dict[str, Any]:
        session = self._get_session_state()
        if session is not None:
            return session
        return self._state

    # Internal helpers -----------------------------------------------------
    def _create_session(self) -> None:
        if not self.session_service:
            return
        try:
            self.session_service.create_session(
                session_id=self.session_id,
                data=self._state,
            )
        except TypeError:
            try:
                self.session_service.create_session(self.session_id, self._state)
            except Exception as exc:
                logger.warning(
                    "ADK SessionService create_session incompatible (%s). Disabling integration.",
                    exc,
                )
                self.session_service = None
        except AttributeError:
            logger.warning("ADK SessionService missing create_session. Disabling integration.")
            self.session_service = None

    def _persist_state(self) -> None:
        if not self.session_service:
            return
        try:
            self.session_service.update_session(
                session_id=self.session_id,
                data=self._state,
            )
        except TypeError:
            try:
                self.session_service.update_session(self.session_id, self._state)
            except Exception as exc:
                logger.warning(
                    "ADK SessionService update_session incompatible (%s). Disabling integration.",
                    exc,
                )
                self.session_service = None
        except AttributeError:
            logger.warning("ADK SessionService missing update_session. Disabling integration.")
            self.session_service = None

    def _get_session_state(self) -> Dict[str, Any] | None:
        if not self.session_service:
            return None
        try:
            session = self.session_service.get_session(session_id=self.session_id)
        except TypeError:
            try:
                session = self.session_service.get_session(self.session_id)
            except Exception as exc:
                logger.warning(
                    "ADK SessionService get_session incompatible (%s). Disabling integration.",
                    exc,
                )
                self.session_service = None
                return None
        except AttributeError:
            logger.warning("ADK SessionService missing get_session. Disabling integration.")
            self.session_service = None
            return None
        return session
