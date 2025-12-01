"""
TrialAURA - Minimal Demo for HuggingFace Spaces
"""
import gradio as gr

# Simple demo interface
with gr.Blocks(title="TrialAURA - Clinical Trial Safety Agent") as demo:
    gr.Markdown("""
    # TrialAURA 🔬
    ### Autonomous Trial Safety & Feasibility Agent
    
    **Demo Version** - Built for MCP 1st Birthday Hackathon
    
    TrialAURA uses three Model Context Protocol (MCP) servers:
    - 📄 **Protocol RAG MCP**: Parse trial protocols with Gemini
    - 👥 **Patient Sim MCP**: Generate synthetic patient cohorts
    - ⚠️ **Safety Ops MCP**: Analyze safety violations
    
    ---
    
    ### Features
    
    This agent analyzes clinical trial protocols by:
    1. Extracting eligibility criteria from PDF protocols
    2. Generating synthetic patient populations for stress-testing
    3. Detecting safety violations and eligibility issues
    4. Drafting regulatory-compliant protocol amendments
    5. Scheduling recurring safety monitoring scans
    
    ### Architecture
    
    Built with:
    - **Gemini API** for LLM capabilities
    - **LlamaIndex** for RAG (document parsing)
    - **Faker** for synthetic patient generation
    - **MCP** for modular server architecture
    - **Gradio** for the UI
    
    ### Safety Notice
    
    ⚠️ All patients are **synthetic** and used purely for safety simulation.
    This agent operates in a simulation context only - it **never provides medical advice** to real patients.
    
    ---
    
    **Status**: Demo deployed to HuggingFace Spaces
    
    Full implementation available at: [GitHub](https://github.com/yourusername/TrialAURA)
    """)
    
    gr.Markdown("""
    ### Quick Start (Local)
    
    ```bash
    # Clone the repository
    git clone https://github.com/yourusername/TrialAURA
    cd TrialAURA
    
    # Install dependencies
    pip install -r requirements.txt
    
    # Set your Gemini API key
    export GEMINI_API_KEY='your-key-here'
    
    # Run the full application
    python backend/gradio_app.py
    ```
    """)

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)
