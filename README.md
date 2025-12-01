# StartupForge

A multi-agent system that transforms startup ideas into comprehensive pitch decks through automated research, analysis, and refinement.

## Overview

StartupForge uses a Google ADK-powered pipeline of specialized AI agents to:
1. **Intake** - Normalize raw startup ideas into structured specifications
2. **Research** - Conduct market research and competitor analysis
3. **Design** - Create product architecture and tech stack recommendations
4. **Model** - Generate financial projections and unit economics
5. **Pitch** - Generate comprehensive pitch deck content
6. **Evaluate** - Score and refine the pitch with auto-refinement loops

## Architecture

```
User Idea
   ↓
[Intake Agent]
   ↓
Parallel Stage ────────────────┐
[Market Research Agent]         │
[Competitor Agent]              │
                                └─────→ Aggregator/Session Store
                                         ↓
                                [Product & Architecture Agent]
                                         ↓
                                [Finance Modeling Agent (tool-enabled)]
                                         ↓
                                [Pitch Generator Agent]
                                         ↓
                                [Evaluator Agent]
                                         ↓
                    ┌────────────────────┴────────────────────┐
                    │                                          │
       Score ≥ threshold or max refinement reached     Score < threshold
                    │                                          │
              Final Output/Export                → Auto Refinement (Max: 2 loops)
                                                        ↓
                                                Ask User if Continue?
                    │                                          │
                   Done                                 If Yes → Loop Again
```

## Project Structure

```
startupforge/
├── src/
│   ├── main.py                          # Entry point
│   ├── config.py                        # Configuration
│   ├── logging_config.py                # Logging setup
│   ├── core/                            # Core orchestration
│   ├── agents/                          # Specialized agents
│   ├── tools/                           # Tool integrations
│   ├── memory/                           # State management
│   └── utils/                            # Helper utilities
├── output/                               # Generated outputs
├── tests/                                # Test suite
├── README.md
└── requirements.txt
```

## Technology Stack

- Google ADK (Agent Development Kit) for shared session/memory services and orchestration
- Google Gemini AI (via ADK `Gemini` model) for reasoning and content generation
- Python 3.12+
- Optional Google Custom Search API for live market and competitor data

## Installation

1. Clone the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set up your Gemini API key:
   
   **Option 1: Environment variable (recommended)**
   ```bash
   export GEMINI_API_KEY="your-gemini-api-key-here"
   ```
   
   **Option 2: Create a .env file**
   ```bash
   echo "GEMINI_API_KEY=your-gemini-api-key-here" > .env
   echo "GEMINI_MODEL_NAME=gemini-1.5-pro" >> .env
   echo "LOG_LEVEL=INFO" >> .env
   ```
   
   Get your API key from: https://aistudio.google.com/app/apikey

4. (Optional) Set additional environment variables:
   ```bash
   export GEMINI_MODEL_NAME="gemini-1.5-pro"
   export LOG_LEVEL="INFO"
   ```

## Usage

Run the main pipeline:

```bash
python -m src.main
```

The system will prompt you for your startup idea and then run through the full pipeline.

### What to Include in Your Startup Idea

When prompted, describe your startup idea. A good description includes:
- **The Problem**: What problem are you solving?
- **The Solution**: How does your product/service solve it?
- **Target Users**: Who will use this?
- **Why Now**: What makes this timely?
- **Any Constraints**: Budget, timeline, technical requirements, etc.

**Example:**
```
I want to build a SaaS platform that helps small restaurants manage their online 
presence and customer reviews across multiple platforms. Restaurant owners spend 
too much time manually checking reviews on different sites and often miss negative 
reviews. My solution is a unified dashboard that aggregates all reviews, uses AI 
to categorize them, suggests response templates, and provides analytics. Target 
users are small to medium restaurants (1-10 locations) without dedicated marketing 
teams.
```

See `EXAMPLES.md` for more detailed examples of good startup idea descriptions.

## Configuration

Edit `src/config.py` to adjust:
- Model settings
- Scoring thresholds
- Maximum refinement loops
- Output paths

## Agents

All agents subclass google-adk's `LlmAgent`, giving them shared tooling, session, and memory services:

- **IntakeAgent** – Normalizes user ideas into structured specs
- **MarketResearchAgent** – Conducts market size and trend analysis
- **CompetitorAgent** – Analyzes competitive landscape
- **ProductArchitectureAgent** – Designs tech stack and architecture
- **FinanceAgent** – Creates financial models and projections
- **PitchAgent** – Generates pitch deck content
- **EvaluatorAgent** – Scores and provides refinement suggestions

## Tools

- **SearchTool**: Web search integration for research
- **ComputeTool**: Business modeling and calculations
- **ExportTool**: JSON and Markdown export
- **ADK Memory Tools**: `load_memory` / `preload_memory` exposed via `MemoryStore` for context recall

## Testing

Run the test suite:

```bash
python -m pytest tests/
```

Or run individual test files:

```bash
python -m unittest tests.test_agents
python -m unittest tests.test_tools
python -m unittest tests.test_pipeline
```

## Output

Generated files are saved to the `output/` directory:
- `results.json` - Structured output data
- `pitch.md` - Human-readable pitch deck
- `logs/` - Agent logs and traces

## Development

Each agent is independent, extendable, and backed by ADK's session + memory services. The orchestrator uses ADK's `Runner` to coordinate execution, while the evaluation loop handles auto-refinement leveraging the shared services for context persistence.



