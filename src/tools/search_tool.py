from typing import Dict, Any, List, Optional
import logging
import requests

from ..config import GOOGLE_SEARCH_API_KEY, GOOGLE_SEARCH_ENGINE_ID

logger = logging.getLogger(__name__)

class SearchTool:
    """
    Web/Google search integration for market research and competitor analysis.
    Uses Google Custom Search API (Programmable Search Engine) if configured.
    Falls back to placeholder if API keys are not set.
    """

    def __init__(self, api_key: Optional[str] = None, search_engine_id: Optional[str] = None):
        self.api_key = api_key or GOOGLE_SEARCH_API_KEY
        self.search_engine_id = search_engine_id or GOOGLE_SEARCH_ENGINE_ID
        self.enabled = bool(self.api_key and self.search_engine_id)
        
        if not self.enabled:
            logger.debug(
                "Google Search API not configured. Set GOOGLE_SEARCH_API_KEY and "
                "GOOGLE_SEARCH_ENGINE_ID environment variables to enable web search. "
                "System will use Gemini's built-in knowledge instead."
            )

    def search(self, query: str, num_results: int = 10) -> List[Dict[str, Any]]:
        """
        Performs a web search using Google Custom Search API.
        
        Args:
            query: Search query string
            num_results: Number of results to return (max 10 per request)
            
        Returns:
            List of search results with title, url, snippet
        """
        logger.info(f"Searching for: {query}")
        
        if not self.enabled:
            logger.warning("Search API not configured, returning placeholder results")
            return [
                {
                    "title": "Search API not configured",
                    "url": "https://example.com",
                    "snippet": "Configure GOOGLE_SEARCH_API_KEY and GOOGLE_SEARCH_ENGINE_ID to enable real search"
                }
            ]
        
        try:
            # Google Custom Search API endpoint
            url = "https://www.googleapis.com/customsearch/v1"
            params = {
                "key": self.api_key,
                "cx": self.search_engine_id,
                "q": query,
                "num": min(num_results, 10)  # Max 10 per request
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            results = []
            
            for item in data.get("items", []):
                results.append({
                    "title": item.get("title", ""),
                    "url": item.get("link", ""),
                    "snippet": item.get("snippet", "")
                })
            
            logger.info(f"Found {len(results)} search results")
            return results
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Search API error: {e}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error during search: {e}")
            return []

    def search_news(self, query: str, num_results: int = 5) -> List[Dict[str, Any]]:
        """
        Search for recent news articles.
        Uses Google Custom Search with date restriction.
        """
        logger.info(f"Searching news for: {query}")
        
        if not self.enabled:
            return []
        
        try:
            url = "https://www.googleapis.com/customsearch/v1"
            params = {
                "key": self.api_key,
                "cx": self.search_engine_id,
                "q": query,
                "num": min(num_results, 10),
                "tbs": "qdr:w"  # Past week
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            results = []
            
            for item in data.get("items", []):
                results.append({
                    "title": item.get("title", ""),
                    "url": item.get("link", ""),
                    "snippet": item.get("snippet", "")
                })
            
            return results
            
        except Exception as e:
            logger.error(f"News search error: {e}")
            return []

    def search_academic(self, query: str, num_results: int = 5) -> List[Dict[str, Any]]:
        """Searches academic papers and research."""
        logger.info(f"Searching academic papers for: {query}")
        # TODO: Implement academic search (e.g., Google Scholar)
        return []

