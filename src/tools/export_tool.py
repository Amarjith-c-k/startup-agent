import json
import os
from typing import Dict, Any
import logging

from ..config import OUTPUT_DIR, PITCH_MD_PATH, RESULTS_JSON_PATH

logger = logging.getLogger(__name__)

class ExportTool:
    """
    Handles export of results to JSON and Markdown formats.
    """

    def __init__(self):
        os.makedirs(OUTPUT_DIR, exist_ok=True)

    def export_json(self, data: Dict[str, Any], filepath: str = None) -> str:
        """
        Exports data to JSON file.
        
        Args:
            data: Dictionary to export
            filepath: Optional custom filepath, defaults to RESULTS_JSON_PATH
            
        Returns:
            Path to exported file
        """
        if filepath is None:
            filepath = RESULTS_JSON_PATH
        
        logger.info(f"Exporting JSON to {filepath}")
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        return filepath

    def export_markdown(self, content: str, filepath: str = None) -> str:
        """
        Exports content to Markdown file.
        
        Args:
            content: Markdown content string
            filepath: Optional custom filepath, defaults to PITCH_MD_PATH
            
        Returns:
            Path to exported file
        """
        if filepath is None:
            filepath = PITCH_MD_PATH
        
        logger.info(f"Exporting Markdown to {filepath}")
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return filepath

    def export_pitch(self, pitch_data: Dict[str, Any]) -> Dict[str, str]:
        """
        Exports pitch in both JSON and Markdown formats.
        
        Args:
            pitch_data: Dictionary containing pitch information
            
        Returns:
            Dictionary with paths to exported files
        """
        # Export structured data as JSON
        json_path = self.export_json(pitch_data)
        
        # Extract markdown content if available
        markdown_content = pitch_data.get("structured_output", {}).get("pitch_markdown", "")
        if not markdown_content:
            # Generate markdown from structured data
            markdown_content = self._generate_markdown_from_pitch(pitch_data)
        
        md_path = self.export_markdown(markdown_content)
        
        return {
            "json_path": json_path,
            "markdown_path": md_path
        }

    def _generate_markdown_from_pitch(self, pitch_data: Dict[str, Any]) -> str:
        """Generates markdown from structured pitch data."""
        sections = pitch_data.get("structured_output", {}).get("pitch_sections", {})
        
        md = "# Startup Pitch\n\n"
        
        for section_name, section_content in sections.items():
            md += f"## {section_name.replace('_', ' ').title()}\n\n"
            md += f"{section_content}\n\n"
        
        return md

