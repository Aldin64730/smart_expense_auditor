import os
import sys
import json
from typing import List, Dict, Any

# Ensure the 'src' directory is in the Python search path to allow clean imports
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

from agent_1_extractor import extract_transactions
from agent_2_auditor import audit_transactions
from agent_3_arbitrator import arbitrate_transaction

def run_expense_audit_pipeline(input_csv: str, rules_json: str, output_json: str):
    """
    Orchestrates the entire multi-agent auditing pipeline.
    1. Agent 1: Extracts and normalizes transaction data.
    2. Agent 2: Checks static rules, separating approvals from flagged anomalies.
    3. Agent 3: Uses Gemini to arbitrate flagged items with business common sense.
    4. Merges results and exports a final audit report.
    """
    print("=" * 60)
    print("🚀 STARTING THE SMART EXPENSE AUDITOR PIPELINE")
    print("=" * 60)
    
    # --- STEP 1: Ingestion & Normalization (Agent 1) ---
    print("\n[Step 1] Invoking Agent 1: The Extractor...")
    try:
        raw_transactions = extract_transactions(input_csv)
        print(f"✔️ Extracted {len(raw_transactions)} transactions from CSV.")
    except Exception as e:
        print(f"❌ Extraction failed: {e}")
        return

    # --- STEP 2: Strict Rule Assessment (Agent 2) ---
    print("\n[Step 2] Invoking Agent 2: The Rules Auditor...")
    try:
        audited_items = audit_transactions(raw_transactions, rules_json)
        
        # Split items into clear passes vs. flagged items needing arbitration
        auto_approved = [item for item in audited_items if item["audit_status"] == "APPROVED"]
        flagged_items = [item for item in audited_items if item["audit_status"] == "FLAGGED"]
        
        print(f"✔️ Rules Engine complete.")
        print(f"    - Clean Approvals: {len(auto_approved)}")
        print(f"    - Flagged for LLM Review: {len(flagged_items)}")
    except Exception as e:
        print(f"❌ Rule auditing failed: {e}")
        return

    # --- STEP 3: Contextual Arbitration (Agent 3) ---
    final_results = []
    
    # Add auto-approved items directly to our final results
    for item in auto_approved:
        final_item = item.copy()
        final_item["final_status"] = "APPROVED"
        final_item["executive_reasoning"] = "Automatically approved by pre-defined corporate rules."
        final_results.append(final_item)
        
    if flagged_items:
        print("\n[Step 3] Invoking Agent 3: The Arbitrator...")
        for i, item in enumerate(flagged_items, 1):
            vendor = item.get("vendor")
            amount = item.get("amount")
            print(f"🤖 [{i}/{len(flagged_items)}] Asking Gemini to arbitrate {vendor} (${amount:.2f})...")
            
            # Send the flagged item to our LLM Agent
            resolved_item = arbitrate_transaction(item)
            final_results.append(resolved_item)
    else:
        print("\n[Step 3] Skipping Agent 3: No transactions required arbitration!")

    # --- STEP 4: Report Compiling & Saving ---
    print("\n[Step 4] Compiling and saving final audit report...")
    
    # Ensure the output directory exists
    output_dir = os.path.dirname(output_json)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    # Compile some high-level metrics for our output file
    approved_count = sum(1 for x in final_results if x.get("final_status") in ["APPROVED", "APPROVED_WITH_EXCEPTION"])
    rejected_count = sum(1 for x in final_results if x.get("final_status") == "REJECTED")
    error_count = sum(1 for x in final_results if "ERROR" in str(x.get("final_status")))
    
    report_data = {
        "meta": {
            "total_transactions": len(final_results),
            "approved": approved_count,
            "rejected": rejected_count,
            "system_errors": error_count
        },
        "transactions": final_results
    }
    
    with open(output_json, "w", encoding="utf-8") as out_file:
        json.dump(report_data, out_file, indent=4)
        
    print("=" * 60)
    print("🎉 AUDIT PIPELINE RUN COMPLETE!")
    print(f"📄 Report written to: {output_json}")
    print(f"📊 Summary: Approved: {approved_count} | Rejected: {rejected_count} | Errors: {error_count}")
    print("=" * 60)


if __name__ == "__main__":
    # Define local filepaths matching your project folder structure
    input_file = os.path.join("data", "input", "transactions.csv")
    rules_file = os.path.join("config", "rules.json")
    output_file = os.path.join("data", "output", "audit_report.json")
    
    run_expense_audit_pipeline(
        input_csv=input_file,
        rules_json=rules_file,
        output_json=output_file
    )