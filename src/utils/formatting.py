from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)

def format_markdown(text: str) -> str:
    """
    Cleans up and formats markdown text.
    
    Args:
        text: Raw markdown text
        
    Returns:
        Formatted markdown text
    """
    # Remove excessive whitespace
    lines = text.split('\n')
    cleaned_lines = []
    
    for line in lines:
        stripped = line.rstrip()
        if stripped or (cleaned_lines and cleaned_lines[-1]):
            cleaned_lines.append(stripped)
    
    return '\n'.join(cleaned_lines)

def format_json_for_display(data: Dict[str, Any], indent: int = 2) -> str:
    """
    Formats JSON data for human-readable display.
    
    Args:
        data: Dictionary to format
        indent: Indentation level
        
    Returns:
        Formatted JSON string
    """
    import json
    return json.dumps(data, indent=indent, ensure_ascii=False)

def format_pitch_section(section_name: str, content: str) -> str:
    """
    Formats a pitch section with proper markdown headers.
    
    Args:
        section_name: Name of the section
        content: Section content
        
    Returns:
        Formatted markdown section
    """
    header = f"## {section_name.replace('_', ' ').title()}\n\n"
    formatted_content = format_markdown(content)
    return header + formatted_content + "\n\n"

def format_list_as_markdown(items: List[str], bullet_char: str = "-") -> str:
    """
    Formats a list of items as markdown.
    
    Args:
        items: List of strings
        bullet_char: Bullet character to use
        
    Returns:
        Formatted markdown list
    """
    return "\n".join(f"{bullet_char} {item}" for item in items) + "\n"

def format_metrics_table(metrics: Dict[str, Any]) -> str:
    """
    Formats metrics as a markdown table.
    
    Args:
        metrics: Dictionary of metric names to values
        
    Returns:
        Formatted markdown table
    """
    if not metrics:
        return ""
    
    lines = ["| Metric | Value |", "|--------|-------|"]
    for key, value in metrics.items():
        formatted_key = key.replace('_', ' ').title()
        lines.append(f"| {formatted_key} | {value} |")
    
    return "\n".join(lines) + "\n"

def cleanup_text(text: str) -> str:
    """
    General text cleanup: removes extra spaces, normalizes line breaks.
    
    Args:
        text: Raw text
        
    Returns:
        Cleaned text
    """
    # Remove excessive whitespace
    import re
    text = re.sub(r'\s+', ' ', text)
    # Normalize line breaks
    text = re.sub(r'\n\s*\n', '\n\n', text)
    return text.strip()

