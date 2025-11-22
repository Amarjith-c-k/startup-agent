from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

def compact_context(state: Dict[str, Any], max_tokens: int = 8000) -> Dict[str, Any]:
    """
    Compacts context by summarizing long sections to avoid token bloat.
    
    Args:
        state: Full session state dictionary
        max_tokens: Maximum token budget (approximate)
        
    Returns:
        Compacted state dictionary
    """
    logger.info("Compacting context to reduce token usage")
    
    compacted = {}
    
    # Keep essential fields
    essential_fields = ["session_id", "idea", "refinement_rounds"]
    for field in essential_fields:
        if field in state:
            compacted[field] = state[field]
    
    # Summarize agent outputs
    agent_outputs = [
        "intake", "market_research", "competitors",
        "product_architecture", "finance", "pitch", "evaluation"
    ]
    
    for agent_output in agent_outputs:
        if agent_output in state and state[agent_output]:
            output = state[agent_output]
            # Extract summary and key structured data
            compacted[agent_output] = {
                "summary": output.get("summary", ""),
                "structured_output": output.get("structured_output", {}),
                # Skip reasoning_notes to save tokens
            }
    
    return compacted

def summarize_text(text: str, max_length: int = 500) -> str:
    """
    Summarizes long text to a maximum length.
    Simple implementation - can be enhanced with LLM summarization.
    
    Args:
        text: Text to summarize
        max_length: Maximum character length
        
    Returns:
        Summarized text
    """
    if len(text) <= max_length:
        return text
    
    # Simple truncation with ellipsis
    # TODO: Implement proper summarization using LLM
    return text[:max_length - 3] + "..."

