"""
Gradio UI Components for Protocol: Zero
"""
import json
from typing import Dict, Any


def format_step_status(update: Dict[str, Any]) -> str:
    """
    Format workflow update as HTML step indicator
    """
    step = update.get("step", "unknown")
    status = update.get("status", "pending")
    message = update.get("message", "")
    
    # Step names
    steps = {
        "init": "Initializing",
        1: "Step 1: Parsing Protocol",
        2: "Step 2: Generating Cohort",
        3: "Step 3: Safety Analysis",
        4: "Step 4: Drafting Amendment",
        5: "Step 5: Scheduling Scans",
        "complete": "Complete",
        "error": "Error"
    }
    
    # Status icons and colors
    icons = {
        "pending": "⚪",
        "connecting": "🔵",
        "connected": "✅",
        "running": "🔵",
        "complete": "✅",
        "success": "✅",
        "skipped": "⏭️",
        "failed": "❌",
        "error": "❌"
    }
    
    colors = {
        "pending": "#gray",
        "connecting": "#3b82f6",
        "connected": "#10b981",
        "running": "#3b82f6",
        "complete": "#10b981",
        "success": "#10b981",
        "skipped": "#9ca3af",
        "failed": "#ef4444",
        "error": "#ef4444"
    }
    
    step_name = steps.get(step, f"Step {step}")
    icon = icons.get(status, "⚪")
    color = colors.get(status, "#gray")
    
    html = f"""
    <div style="padding: 20px; background: linear-gradient(135deg, {color}22 0%, {color}11 100%); 
                border-left: 4px solid {color}; border-radius: 8px; margin: 10px 0;">
        <div style="display: flex; align-items: center; gap: 10px;">
            <span style="font-size: 24px;">{icon}</span>
            <div>
                <h3 style="margin: 0; color: {color};">{step_name}</h3>
                <p style="margin: 5px 0 0 0; color: #666;">{message}</p>
            </div>
        </div>
    </div>
    """
    
    # If complete, show summary
    if step == "complete" and "summary" in update:
        summary = update["summary"]
        html += f"""
        <div style="padding: 20px; background: #f0fdf4; border-radius: 8px; margin-top: 10px;">
            <h4 style="margin-top: 0;">Workflow Summary</h4>
            <ul>
                <li><strong>Patients Analyzed:</strong> {summary.get('patients_analyzed', 0)}</li>
                <li><strong>Violations Found:</strong> {summary.get('violations_found', 0)}</li>
                <li><strong>Amendment Generated:</strong> {'Yes' if summary.get('amendment_generated') else 'No'}</li>
                <li><strong>Scans Scheduled:</strong> {'Yes' if summary.get('scans_scheduled') else 'No'}</li>
            </ul>
        </div>
        """
    
    return html


def format_artifact(artifact: Any) -> Dict:
    """
    Format artifact for JSON viewer
    """
    if isinstance(artifact, dict):
        return artifact
    elif isinstance(artifact, str):
        try:
            return json.loads(artifact)
        except:
            return {"text": artifact}
    else:
        return {"data": str(artifact)}


def create_step_indicator_all() -> str:
    """
    Create full step indicator showing all 5 steps
    """
    steps = [
        "Step 1: Parsing Protocol",
        "Step 2: Generating Cohort",
        "Step 3: Safety Analysis",
        "Step 4: Drafting Amendment",
        "Step 5: Scheduling Scans"
    ]
    
    html = "<div style='display: flex; flex-direction: column; gap: 10px;'>"
    
    for i, step in enumerate(steps, 1):
        html += f"""
        <div style="padding: 10px; background: #f9fafb; border-left: 3px solid #e5e7eb; border-radius: 4px;">
            <span style="color: #9ca3af;">⚪</span> {step}
        </div>
        """
    
    html += "</div>"
    return html
