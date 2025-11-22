import os

# Try to load from .env file if python-dotenv is available
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv is optional

# Central configuration file

# Gemini API Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError(
        "GEMINI_API_KEY environment variable is required. "
        "Set it with: export GEMINI_API_KEY='your-api-key' "
        "or create a .env file with GEMINI_API_KEY=your-api-key"
    )

GEMINI_MODEL_NAME = os.getenv("GEMINI_MODEL_NAME", "gemini-1.5-pro")
PROJECT_NAME = "StartupForge"

# Scoring threshold & loop config
EVAL_SCORE_THRESHOLD = 85
MAX_AUTO_REFINEMENT_LOOPS = 2

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# Google Custom Search API (optional - for web search)
GOOGLE_SEARCH_API_KEY = os.getenv("GOOGLE_SEARCH_API_KEY", None)
GOOGLE_SEARCH_ENGINE_ID = os.getenv("GOOGLE_SEARCH_ENGINE_ID", None)

# Output paths
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "output")
PITCH_MD_PATH = os.path.join(OUTPUT_DIR, "pitch.md")
RESULTS_JSON_PATH = os.path.join(OUTPUT_DIR, "results.json")
LOG_DIR = os.path.join(OUTPUT_DIR, "logs")
