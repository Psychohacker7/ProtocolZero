"""
Gradio Application for TrialAURA - HF Spaces Stub Version
"""
import gradio as gr

# Stub app for HF Spaces demo
with gr.Blocks(title="TrialAURA - Clinical Trial Safety Agent") as app:
    gr.Markdown("""
    # TrialAURA 🔬
    ### Autonomous Trial Safety & Feasibility Agent
    
    **MCP 1st Birthday Hackathon Submission**
    
    ## Overview
    
    TrialAURA is an AI agent that analyzes clinical trial protocols using three Model Context Protocol (MCP) servers:
    
    ### Architecture
    
    1. **Protocol RAG MCP Server** 
       - Parses clinical trial protocol PDFs
       - Extracts eligibility criteria using Gemini + LlamaIndex
       - Structures criteria as queryable data
    
    2. **Patient Sim MCP Server**
       - Generates synthetic patient cohorts using Faker
       - Configurable stress-test parameters (% on warfarin, CKD, etc.)
       - Creates realistic medical histories for safety simulation
    
    3. **Safety Ops MCP Server**
       - Validates patients against extracted criteria
       - Detects safety violations and eligibility issues
       - Schedules recurring safety monitoring scans via Blaxel
    
    ### Workflow
    
    ```
    Upload Protocol PDF
         ↓
    Extract Criteria (Gemini)
         ↓
    Generate Synthetic Cohort (Faker)
         ↓
    Analyze Safety Violations
         ↓
    Draft Protocol Amendment (Gemini)
         ↓
    Schedule Recurring Scans (Blaxel)
    ```
    
    ### Key Features
    
    - **Glass Box UI**: Real-time workflow visualization
    - **Safety-First**: All patients are synthetic, used purely for simulation
    - **Regulatory-Ready**: Generates formal protocol amendment documents
    - **Modular Design**: Three independent MCP servers
    - **Stress Testing**: Configurable violation rates to find edge cases
    
    ### Tech Stack
    
    - **Gemini API** - LLM capabilities
    - **LlamaIndex** - RAG for document parsing
    - **Faker** - Synthetic patient generation
    - **MCP (Model Context Protocol)** - Server architecture
    - **Gradio** - User interface
    - **Blaxel** - Operations orchestration
    - **Modal** (optional) - Serverless scaling
    
    ### Running Locally
    
    Full implementation with all MCP servers:
    
    ```bash
    git clone https://github.com/yourusername/TrialAURA
    cd TrialAURA
    
    # Install Python 3.13 (Modal compatibility)
    brew install python@3.13
    
    # Create virtual environment
    python3.13 -m venv venv
    source venv/bin/activate
    
    # Install dependencies
    pip install -r requirements.txt
    
    # Set API keys
    export GEMINI_API_KEY='your-key'
    
    # Run full application
    python backend/gradio_app.py
    ```
    
    ### Safety Notice
    
    ⚠️ **IMPORTANT**: TrialAURA operates in a **safety simulation context only**:
    - All "patients" are **synthetic** and used purely for design/simulation
    - This agent **NEVER provides medical advice** to real patients
    - It **NEVER makes enrollment decisions** for real trials
    - Outputs are **simulation tools for protocol designers**, not clinical decisions
    
    ### Demo Limitations
    
    This HF Spaces deployment is a **demo version**. The full implementation requires:
    - Local MCP server processes
    - Gemini API key
    - Python 3.13 environment
    
    📦 **Full Code**: Available in the GitHub repository
    
    🏆 **Built for**: MCP 1st Birthday Hackathon
    """)

if __name__ == "__main__":
    app.launch()
