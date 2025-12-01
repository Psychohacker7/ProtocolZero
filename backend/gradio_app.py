"""
Gradio Application for Protocol: Zero
Glass Box UI with real-time streaming workflow
"""
import gradio as gr
import json
import asyncio
from pathlib import Path
import sys

# Add parent and backend directories to path
sys.path.append(str(Path(__file__).parent.parent))  # For ui module
sys.path.append(str(Path(__file__).parent))  # For backend modules

from agent import ProtocolZeroAgent
from ui.components import format_step_status, format_artifact
from ui.theme import doom64_theme


# Custom CSS for additional styling
custom_css = """
/* Import gaming fonts from Google Fonts */
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;600;700;900&family=Rajdhani:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

/* Global improvements */
.gradio-container {
    font-family: 'Rajdhani', 'Orbitron', sans-serif !important;
}

/* Headers with gaming aesthetic */
h1, h2, h3, h4 {
    font-family: 'Orbitron', sans-serif !important;
    font-weight: 700 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.05em !important;
}

/* Main title glow effect */
h1 {
    color: #FF5500 !important;
    text-shadow: 0 0 10px rgba(255, 85, 0, 0.5),
                 0 0 20px rgba(255, 85, 0, 0.3),
                 0 0 30px rgba(255, 85, 0, 0.2);
}

/* Button enhancements */
.primary {
    background: linear-gradient(135deg, #FF5500 0%, #CC4400 100%) !important;
    border: 2px solid #FF7733 !important;
    box-shadow: 0 4px 15px rgba(255, 85, 0, 0.4),
                0 0 20px rgba(255, 85, 0, 0.2) !important;
    transition: all 0.3s ease !important;
}

.primary:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 20px rgba(255, 85, 0, 0.6),
                0 0 30px rgba(255, 85, 0, 0.4) !important;
}

/* Input fields with sharp edges */
input, textarea, select {
    border-radius: 0 !important;
    border: 2px solid #404040 !important;
    background: #1A1A1A !important;
    transition: border-color 0.3s ease !important;
}

input:focus, textarea:focus {
    border-color: #FF5500 !important;
    box-shadow: 0 0 10px rgba(255, 85, 0, 0.3) !important;
}

/* Containers with subtle borders */
.block {
    border-radius: 0 !important;
    border: 1px solid #333 !important;
    background: linear-gradient(180deg, #1F1F1F 0%, #171717 100%) !important;
}

/* Status indicators */
.wrap {
    background: #0A0A0A !important;
}

/* Slider styling */
input[type="range"] {
    accent-color: #FF5500 !important;
}

/* Code blocks */
pre, code {
    font-family: 'JetBrains Mono', monospace !important;
    background: #0A0A0A !important;
    border: 1px solid #262626 !important;
    border-radius: 0 !important;
}

/* JSON viewer */
.json-holder {
    background: #0A0A0A !important;
    border: 2px solid #262626 !important;
    border-radius: 0 !important;
}

/* File upload area */
.file-preview {
    border: 2px dashed #404040 !important;
    border-radius: 0 !important;
    background: #171717 !important;
    transition: all 0.3s ease !important;
}

.file-preview:hover {
    border-color: #FF5500 !important;
    background: #1F1F1F !important;
}

/* Scrollbars */
::-webkit-scrollbar {
    width: 12px;
    height: 12px;
}

::-webkit-scrollbar-track {
    background: #171717;
}

::-webkit-scrollbar-thumb {
    background: #404040;
    border: 2px solid #171717;
}

::-webkit-scrollbar-thumb:hover {
    background: #FF5500;
}

/* Animations */
@keyframes pulse-glow {
    0%, 100% { box-shadow: 0 0 10px rgba(255, 85, 0, 0.3); }
    50% { box-shadow: 0 0 20px rgba(255, 85, 0, 0.6); }
}

.running {
    animation: pulse-glow 2s ease-in-out infinite;
}
"""


def run_workflow_sync(protocol_file, n_patients, warfarin_pct, ckd_pct, schedule_scans, trial_id):
    """
    Wrapper to run async workflow in Gradio (which expects sync functions)
    """
    # Create event loop
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    try:
        # Initialize agent
        agent = ProtocolZeroAgent()
        
        # Configuration
        config = {
            "n_patients": n_patients,
            "stress_test_params": {
                "warfarin_pct": warfarin_pct / 100.0,  # Convert percentage to decimal
                "ckd_pct": ckd_pct / 100.0
            },
            "schedule_scans": schedule_scans,
            "trial_id": trial_id
        }
        
        # Execute workflow and yield updates
        workflow_gen = agent.execute_workflow(protocol_file.name, config)
        
        for update in loop.run_until_complete(collect_updates(workflow_gen)):
            # Format update for UI
            step_html = format_step_status(update)
            artifact_display = format_artifact(update.get("artifact", {}))
            
            yield (
                step_html,  # Step indicator HTML
                artifact_display,  # Artifact viewer
                update.get("message", "")  # Status message
            )
    
    finally:
        loop.close()


async def collect_updates(async_gen):
    """Collect all updates from async generator"""
    async for update in async_gen:
        yield update


# Build the Gradio app
app = gr.Blocks(title="Protocol: Zero - Clinical Trial Safety Agent")

with app:
    gr.Markdown("""
    # Protocol: Zero 🔬
    ### Autonomous Trial Safety & Feasibility Agent
    
    Upload a clinical trial protocol to:
    1. 📄 **Parse** eligibility criteria
    2. 👥 **Generate** synthetic patient cohort  
    3. ⚠️ **Analyze** safety violations
    4. 📝 **Draft** protocol amendment
    5. 🔄 **Schedule** recurring safety scans
    """)
    
    with gr.Row():
        # Left column: Configuration & Controls
        with gr.Column(scale=1):
            gr.Markdown("### Upload Protocol")
            protocol_file = gr.File(
                label="Protocol PDF",
                file_types=[".pdf"],
                type="filepath"
            )
            
            gr.Markdown("### Configuration")
            trial_id = gr.Textbox(
                label="Trial ID",
                value="CARDIAC-001",
                placeholder="e.g., CARDIAC-001"
            )
            
            n_patients = gr.Slider(
                label="Cohort Size",
                minimum=100,
                maximum=5000,
                value=1000,
                step=100
            )
            
            gr.Markdown("### Stress-Test Parameters")
            warfarin_pct = gr.Slider(
                label="Warfarin % (safety-critical)",
                minimum=0,
                maximum=50,
                value=20,
                step=5
            )
            
            ckd_pct = gr.Slider(
                label="CKD % (chronic kidney disease)",
                minimum=0,
                maximum=50,
                value=20,
                step=5
            )
            
            schedule_scans = gr.Checkbox(
                label="Schedule recurring safety scans",
                value=True
            )
            
            run_btn = gr.Button("🚀 Run Safety Analysis", variant="primary", size="lg")
        
        # Right column: Results
        with gr.Column(scale=2):
            gr.Markdown("### Workflow Progress")
            
            step_indicator = gr.HTML("""
            <div style="padding: 20px; background: #f0f0f0; border-radius: 8px;">
                <h4>Ready to start</h4>
                <p>Upload a protocol and click Run to begin analysis.</p>
            </div>
            """)
            
            status_message = gr.Textbox(
                label="Status",
                value="Idle",
                interactive=False
            )
            
            gr.Markdown("### Artifacts")
            
            artifact_viewer = gr.JSON(
                label="Current Artifact",
                value={}
            )
    
    # Event handler
    run_btn.click(
        fn=run_workflow_sync,
        inputs=[protocol_file, n_patients, warfarin_pct, ckd_pct, schedule_scans, trial_id],
        outputs=[step_indicator, artifact_viewer, status_message]
    )
    
    gr.Markdown("""
    ---
    ### About Protocol: Zero
    
    This agent uses:
    - **Protocol RAG MCP Server** (LlamaIndex + Gemini) for protocol parsing
    - **Patient Sim MCP Server** (Faker) for synthetic cohort generation  
    - **Safety Ops MCP Server** (Blaxel) for recurring scan scheduling
    
    All patients are **synthetic** and used purely for safety simulation.
    """)


if __name__ == "__main__":
    app.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False
    )
