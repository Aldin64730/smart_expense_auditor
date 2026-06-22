import json
import os
from typing import List, Dict, Any

def audit_transactions(transactions: List[Dict[str, Any]], rules_path: str) -> List[Dict[str, Any]]:
    """
    Agent 2: The Rules Auditor
    Applies the hard-coded corporate rules from rules.json to the normalized 
    transactions. Automatically approves clear matches and flags anomalies for the LLM.
    """
    # 1. Load the rules from the JSON configuration file
    if not os.path.exists(rules_path):
        raise FileNotFoundError(f"Configuration file not found at: {rules_path}")
        
    with open(rules_path, 'r', encoding='utf-8') as file:
        rules = json.load(file)
        
    max_threshold = rules.get("max_amount_threshold", 100.0)
    approved_vendors = rules.get("approved_vendors", [])
    
    audited_transactions = []
    
    # 2. Evaluate each transaction deterministically
    for tx in transactions:
        amount = tx.get("amount", 0.0)
        vendor = tx.get("vendor", "")
        
        # Check rule conditions
        is_over_threshold = amount > max_threshold
        is_approved_vendor = vendor in approved_vendors
        
        # Create a copy of the transaction so we don't mutate the original input data
        audited_tx = tx.copy()
        
        # 3. Apply the routing logic
        if not is_over_threshold and is_approved_vendor:
            # Passes all programmatic rules cleanly
            audited_tx["audit_status"] = "APPROVED"
            audited_tx["flag_reasons"] = []
        else:
            # Something tripped the wire. We need to collect why.
            audited_tx["audit_status"] = "FLAGGED"
            reasons = []
            if is_over_threshold:
                reasons.append(f"Amount ${amount:.2f} exceeds threshold of ${max_threshold:.2f}")
            if not is_approved_vendor:
                reasons.append(f"Vendor '{vendor}' is not on the pre-approved list")
                
            audited_tx["flag_reasons"] = reasons
            
        audited_transactions.append(audited_tx)
        
    return audited_transactions

# This block allows you to test Agent 2 independently by mimicking Agent 1's output
if __name__ == "__main__":
    print("--- Testing Agent 2: Rules Auditing ---")
    
    # Mock data exactly matching what Agent 1 outputs
    mock_agent_1_output = [
        {"transaction_id": "TXN1001", "vendor": "AWS", "amount": 45.0, "description": "Monthly cloud hosting for staging environment"},
        {"transaction_id": "TXN1002", "vendor": "Courtyard Marriott", "amount": 150.0, "description": "Lodging for tech conference presentation"},
        {"transaction_id": "TXN1003", "vendor": "Steam Games", "amount": 80.0, "description": "Team building video game licenses"},
        {"transaction_id": "TXN1004", "vendor": "GitHub", "amount": 25.0, "description": "Team copilot seats"},
        {"transaction_id": "TXN1005", "vendor": "Target", "amount": 115.45, "description": "Office snacks and breakdown coffee pods"}
    ]
    
    rules_file_path = os.path.join("config", "rules.json")
    
    try:
        audited_results = audit_transactions(mock_agent_1_output, rules_file_path)
        print(json.dumps(audited_results, indent=4))
        
        # Quick summary stats
        approved_count = sum(1 for t in audited_results if t["audit_status"] == "APPROVED")
        flagged_count = sum(1 for t in audited_results if t["audit_status"] == "FLAGGED")
        print(f"\n[Success] Agent 2 finished. Automated Approvals: {approved_count} | Flagged for LLM: {flagged_count}")
        
    except Exception as e:
        print(f"[Error] Failed to run Agent 2: {e}")