from typing import Dict, Any, List, Optional, Tuple
import logging

logger = logging.getLogger(__name__)

def validate_state(state: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    Validates session state for consistency and required fields.
    
    Args:
        state: Session state dictionary
        
    Returns:
        Tuple of (is_valid, list_of_errors)
    """
    errors = []
    
    # Check required top-level fields
    required_fields = ["session_id", "idea"]
    for field in required_fields:
        if field not in state or state[field] is None:
            errors.append(f"Missing required field: {field}")
    
    # Validate agent outputs if present
    agent_outputs = [
        "intake", "market_research", "competitors",
        "product_architecture", "finance", "pitch", "evaluation"
    ]
    
    for agent_output in agent_outputs:
        if agent_output in state and state[agent_output]:
            output = state[agent_output]
            if not isinstance(output, dict):
                errors.append(f"{agent_output} must be a dictionary")
            elif "structured_output" not in output:
                errors.append(f"{agent_output} missing 'structured_output' field")
    
    # Validate evaluation score if present
    if "evaluation" in state and state["evaluation"]:
        eval_output = state["evaluation"].get("structured_output", {})
        score = eval_output.get("score")
        if score is not None:
            if not isinstance(score, (int, float)):
                errors.append("Evaluation score must be a number")
            elif score < 0 or score > 100:
                errors.append("Evaluation score must be between 0 and 100")
    
    is_valid = len(errors) == 0
    if not is_valid:
        logger.warning(f"State validation failed: {errors}")
    
    return is_valid, errors

def validate_agent_output(agent_name: str, output: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    Validates output from a specific agent.
    
    Args:
        agent_name: Name of the agent
        output: Agent output dictionary
        
    Returns:
        Tuple of (is_valid, list_of_errors)
    """
    errors = []
    
    required_fields = ["summary", "structured_output"]
    for field in required_fields:
        if field not in output:
            errors.append(f"{agent_name} output missing '{field}' field")
    
    if "structured_output" in output:
        if not isinstance(output["structured_output"], dict):
            errors.append(f"{agent_name} structured_output must be a dictionary")
    
    is_valid = len(errors) == 0
    if not is_valid:
        logger.warning(f"{agent_name} output validation failed: {errors}")
    
    return is_valid, errors

def ensure_data_consistency(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Ensures data consistency between agents (e.g., industry matches across agents).
    
    Args:
        state: Session state dictionary
        
    Returns:
        State dictionary with consistency fixes applied
    """
    logger.info("Checking data consistency across agents")
    
    # Example: Ensure industry is consistent
    if "intake" in state and state["intake"]:
        industry = state["intake"].get("structured_output", {}).get("industry")
        if industry:
            # Propagate industry to other agents if needed
            if "market_research" in state and state["market_research"]:
                market_output = state["market_research"].get("structured_output", {})
                if "industry" not in market_output:
                    market_output["industry"] = industry
    
    # TODO: Add more consistency checks as needed
    
    return state

