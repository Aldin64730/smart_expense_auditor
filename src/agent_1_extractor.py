import csv
import os
from typing import List, Dict, Any

def extract_transactions(file_path: str) -> List[Dict[str, Any]]:
    """
    Agent 1: The Extractor
    Reads a raw CSV expense report, cleans up column names, 
    and normalizes the data into a standardized dictionary contract.
    """
    normalized_transactions = []
    
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Input expense file not found at: {file_path}")
        
    with open(file_path, mode='r', encoding='utf-8') as file:
        # csv.DictReader automatically maps the header row into dictionary keys
        reader = csv.DictReader(file)
        
        for row in reader:
            try:
                # Normalize column mappings to our strict down-stream contract
                # Also clean whitespace and convert types where necessary
                normalized_item = {
                    "transaction_id": row.get("transaction_id", "").strip(),
                    "vendor": row.get("company_or_merchant", "").strip(),
                    "amount": float(row.get("cost", 0.0).strip()),
                    "description": row.get("item_description", "").strip()
                }
                normalized_transactions.append(normalized_item)
            except ValueError as e:
                # Log or handle cases where data conversion fails (e.g., non-numeric amounts)
                print(f"Skipping corrupt row due to error: {e}")
                continue
                
    return normalized_transactions

# This block allows you to test Agent 1 completely independently
if __name__ == "__main__":
    # Test path pointing relative to the root project structure
    test_path = os.path.join("data", "input", "transactions.csv")
    
    try:
        print("--- Testing Agent 1: Extraction ---")
        extracted_data = extract_transactions(test_path)
        
        # Pretty print the list of normalized dictionary structures
        import json
        print(json.dumps(extracted_data, indent=4))
        print(f"\n[Success] Agent 1 successfully extracted {len(extracted_data)} transactions.")
        
    except Exception as e:
        print(f"[Error] Failed to run Agent 1: {e}")