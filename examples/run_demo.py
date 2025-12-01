"""
Demo script for Protocol: Zero
Demonstrates complete end-to-end workflow
"""
import asyncio
import sys
from pathlib import Path

# Add backend to path
sys.path.append(str(Path(__file__).parent.parent / "backend"))

from agent import ProtocolZeroAgent


async def run_demo():
    """
    Run a complete demo workflow with the cardiac trial protocol
    """
    print("=" * 60)
    print("PROTOCOL: ZERO - DEMO WORKFLOW")
    print("=" * 60)
    print()
    
    # Initialize agent
    agent = ProtocolZeroAgent()
    
    # Configuration
    config = {
        "n_patients": 1000,
        "stress_test_params": {
            "warfarin_pct": 0.20,  # 20% on warfarin (safety-critical exclusion)
            "ckd_pct": 0.20        # 20% with chronic kidney disease
        },
        "schedule_scans": True,
        "trial_id": "CARDIAC-DEMO-001"
    }
    
    # Protocol path (create a dummy one if needed)
    protocol_path = Path(__file__).parent / "cardiac_trial_protocol.txt"
    
    if not protocol_path.exists():
        print(f"⚠️  Sample protocol not found at {protocol_path}")
        print("   Creating a mock protocol for demo purposes...")
        create_sample_protocol(protocol_path)
    
    print(f"📄 Protocol: {protocol_path}")
    print(f"👥 Cohort size: {config['n_patients']}")
    print(f"⚠️  Stress test: {config['stress_test_params']['warfarin_pct']*100}% warfarin, {config['stress_test_params']['ckd_pct']*100}% CKD")
    print()
    
    # Execute workflow
    print("🚀 Starting workflow...")
    print()
    
    async for update in agent.execute_workflow(str(protocol_path), config):
        step = update.get("step", "")
        status = update.get("status", "")
        message = update.get("message", "")
        
        # Print progress
        if status == "running":
            print(f"  🔵 {message}")
        elif status in ["complete", "connected"]:
            print(f"  ✅ {message}")
        elif status == "skipped":
            print(f"  ⏭️  {message}")
        elif status in ["failed", "error"]:
            print(f"  ❌ {message}")
        
        # Print artifacts for key steps
        if "artifact" in update and update["step"] in [1, 2, 3]:
            print(f"     Artifact: {update['artifact']}")
        
        print()
    
    print("=" * 60)
    print("DEMO COMPLETE")
    print("=" * 60)
    print()
    print("Next steps:")
    print("  1. Review artifacts in `data/` directory")
    print("  2. Check amendment draft for regulatory language")
    print("  3. Verify Blaxel dashboard for scheduled scans")
    print()


def create_sample_protocol(path: Path):
    """Create a sample protocol text file for demo"""
    content = """
    CLINICAL TRIAL PROTOCOL
    
    Study Title: A Phase 3, Randomized, Double-Blind Study of CardioRegen 
                 in Patients with Heart Failure
    
    Protocol Number: CARDIAC-DEMO-001
    Version: 1.0
    Date: 2025-01-15
    
    ELIGIBILITY CRITERIA
    
    Inclusion Criteria:
    1. Age: 50 to 75 years, inclusive
    2. Diagnosed with heart failure (NYHA Class II-III)
    3. Left ventricular ejection fraction (LVEF) < 40%
    4. On stable heart failure therapy for at least 3 months
    
    Exclusion Criteria:
    1. Current warfarin therapy or use within 14 days of screening
    2. Novel oral anticoagulants (NOACs) unless willing to discontinue
    3. Severe renal impairment (eGFR < 30 mL/min/1.73m²)
    4. Recent myocardial infarction (within 3 months)
    5. Uncontrolled hypertension (BP > 180/110 mmHg)
    
    SAFETY CONSIDERATIONS
    
    The study drug CardioRegen has a potential interaction with warfarin
    that may increase bleeding risk. All patients must be screened for
    current anticoagulant use and have INR checked at baseline.
    
    Patients with chronic kidney disease require enhanced monitoring
    due to altered drug metabolism.
    """
    
    path.write_text(content)
    print(f"  ✅ Created sample protocol at {path}")


if __name__ == "__main__":
    asyncio.run(run_demo())
