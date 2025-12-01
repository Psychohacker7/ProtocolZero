# TrialAURA 🔬

**Autonomous Trial Safety & Feasibility Agent for Clinical Trials**

TrialAURA is an AI agent that parses clinical trial protocols, generates synthetic patient cohorts, detects safety issues, and produces regulatory-ready protocol amendments—all in a transparent "Glass Box" UI.

![Architecture](docs/architecture.png)

## Features

- **📄 Protocol Parsing** (LlamaIndex + Gemini): Extract eligibility criteria from trial protocols
- **👥 Synthetic Cohorts** (Faker/Modal): Generate realistic patient populations for stress-testing
- **⚠️ Safety Analysis**: Detect eligibility violations and safety risks
- **📝 Amendment Drafting** (Gemini): Produce regulatory-style protocol amendments
- **🔄 Recurring Scans** (Blaxel): Schedule automated safety monitoring

## Architecture

```
Gradio UI (Browser)
       ↓
Gradio App (Agent Orchestrator)
       ↓
   ┌──┴──┬──────────┐
Protocol  Patient   Safety Ops
RAG MCP   Sim MCP   MCP (Blaxel)
+Gemini   +Faker    +Sandboxes
```

### Key Components

1. **Protocol RAG MCP Server** (`mcp-servers/protocol_rag/`)
   - LlamaIndex for document parsing
   - Google Gemini for reasoning
   - ChromaDB for vector search

2. **Patient Simulation MCP Server** (`mcp-servers/patient_sim/`)
   - Faker for synthetic data generation
   - Configurable stress-test parameters
   - Realistic medical demographics

3. **Safety Operations MCP Server** (`mcp-servers/safety_ops/`)
   - Blaxel SDK for workflow orchestration
   - Recurring scan scheduling
   - Telemetry integration

4. **Gradio Application** (`backend/gradio_app.py`)
   - Real-time streaming workflow
   - Glass Box UI (left: steps, right: artifacts)
   - Protocol upload and configuration

## Installation

### Prerequisites

- Python 3.13 (Modal requires 3.13, not 3.14+)
- API Keys:
  - `GEMINI_API_KEY` (required): [Get from Google AI Studio](https://makersuite.google.com/app/apikey)
  - `BL_WORKSPACE` + `BL_API_KEY` (optional): Blaxel credentials
  - `MODAL_TOKEN` (optional): For serverless patient generation
  - `LLAMA_CLOUD_API_KEY` (optional): For advanced PDF parsing

### Quick Start

1. **Clone and install dependencies:**

```bash
git clone https://github.com/yourusername/ProtocolZero.git
cd ProtocolZero

# Install Python 3.13 if needed (macOS)
brew install python@3.13

# Create virtual environment with Python 3.13
python3.13 -m venv venv
source venv/bin/activate

# Install all dependencies
pip install -r requirements.txt
```

2. **Set environment variables:**

```bash
export GEMINI_API_KEY="your-gemini-api-key"
export BL_WORKSPACE="your-blaxel-workspace"  # Optional
export BL_API_KEY="your-blaxel-api-key"      # Optional
```

3. **Run the application:**

```bash
python backend/gradio_app.py
```

4. **Access the UI:**

Open `http://localhost:7860` in your browser.

### Docker Setup

```bash
docker-compose up
```

Access at `http://localhost:7860`.

## Usage

### Example: Cardiac Trial Analysis

1. **Upload Protocol**: Use `examples/cardiac_trial_protocol.pdf` (or your own)
2. **Configure**:
   - Trial ID: `CARDIAC-001`
   - Cohort Size: `1000`
   - Warfarin %: `20%` (stress-test safety-critical exclusion)
   - CKD %: `20%`
3. **Run Analysis**: Click "🚀 Run Safety Analysis"
4. **View Results**:
   - Step-by-step progress in left panel
   - Artifacts (criteria, cohort stats, violations, amendment) in right panel

### Programmatic Usage

```python
import asyncio
from backend.agent import ProtocolZeroAgent

async def main():
    agent = ProtocolZeroAgent()
    
    config = {
        "n_patients": 1000,
        "stress_test_params": {"warfarin_pct": 0.2, "ckd_pct": 0.2},
        "schedule_scans": True,
        "trial_id": "CARDIAC-001"
    }
    
    async for update in agent.execute_workflow("protocol.pdf", config):
        print(update)

asyncio.run(main())
```

## Example Output

**Step 3: Safety Analysis**
```json
{
  "total_violations": 203,
  "unique_patients": 203,
  "common_violations": [
    "Patient on excluded medication: warfarin"
  ]
}
```

**Step 4: Amendment Draft**
```
PROTOCOL SAFETY AMENDMENT

Amendment Summary:
Safety analysis of 1,000 simulated patients has identified a significant 
contraindication risk related to warfarin co-administration...

Proposed Protocol Changes:
1. Add to Exclusion Criteria:
   - Current warfarin therapy (within 14 days of screening)
   - Novel oral anticoagulants (NOACs) unless willing to discontinue

2. Monitoring Requirements:
   - INR screening for all patients at baseline
   - Enhanced bleeding risk assessment
...
```

## Configuration

### Stress-Test Parameters

Adjust in the UI or programmatically:

```python
stress_test_params = {
    "warfarin_pct": 0.3,   # 30% on warfarin (safety-critical)
    "ckd_pct": 0.25,       # 25% with chronic kidney disease
    "age_skew": "old"      # Skew age distribution (young/old)
}
```

### MCP Server Configuration

Each server can run independently:

```bash
# Protocol RAG Server
python mcp-servers/protocol_rag/server.py

# Patient Sim Server
python mcp-servers/patient_sim/server.py

# Safety Ops Server
python mcp-servers/safety_ops/server.py
```

## Development

### Running Tests

```bash
pytest tests/
```

### Project Structure

```
ProtocolZero/
├── mcp-servers/
│   ├── protocol_rag/      # LlamaIndex + Gemini
│   ├── patient_sim/       # Faker + Modal
│   └── safety_ops/        # Blaxel orchestration
├── backend/
│   ├── agent.py           # Main orchestrator
│   ├── gradio_app.py      # Gradio UI
│   └── models.py          # Pydantic schemas
├── ui/
│   ├── components.py      # UI components
│   ├── layout.py          # Layout builder
│   └── theme.py           # Custom theme
├── examples/
│   └── cardiac_trial_protocol.pdf
├── tests/
└── README.md
```

## Safety & Limitations

⚠️ **Important**: TrialAURA operates in a **safety simulation context only**:

- All "patients" are **synthetic** and used purely for design/simulation
- This agent **NEVER provides medical advice** to real patients
- Protocol amendments require human expert review before implementation
- Not a substitute for proper regulatory review and approval processes

## Roadmap

- [ ] Drug interaction knowledge base integration
- [ ] Multi-protocol comparison mode
- [ ] FDA submission formatting
- [ ] Real-time collaboration features
- [ ] Integration with clinicaltrials.gov

## Contributing

Contributions welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT License - see [LICENSE](LICENSE)

## Citation

If you use TrialAURA in your research:

```bibtex
@software{protocolzero2025,
  title={TrialAURA - Autonomous Trial Safety Agent},
  author={Your Name},
  year={2025},
  url={https://github.com/yourusername/ProtocolZero}
}
```

## Support

- GitHub Issues: [Issues](https://github.com/yourusername/ProtocolZero/issues)
- Documentation: [Docs](https://protocolzero.readthedocs.io)

---

**Built with**: Gemini API · LlamaIndex · Blaxel · Gradio · MCP
