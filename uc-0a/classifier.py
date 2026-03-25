"""
UC-0A — Complaint Classifier
Production implementation based on R.I.C.E (agents.md) and skills.md.
"""
import argparse
import csv
import re
import os

# Configuration from agents.md
SEVERITY_KEYWORDS = ["injury", "child", "school", "hospital", "ambulance", "fire", "hazard", "fell", "collapse"]

CATEGORY_MAP = {
    "Pothole": ["pothole", "pit", "hole"],
    "Flooding": ["flood", "waterlog", "overflow"],
    "Streetlight": ["streetlight", "lamp", "darkness", "light"],
    "Waste": ["waste", "garbage", "trash", "debris", "dump"],
    "Noise": ["noise", "loud", "sound", "music"],
    "Road Damage": ["crack", "pavement", "broken road", "surface"],
    "Heritage Damage": ["heritage", "monument", "statue", "historic"],
    "Heat Hazard": ["heat", "hot", "exhaustion", "sunstroke", "summer"],
    "Drain Blockage": ["drain", "clog", "sewage", "gutter", "block"]
}

VALID_CATEGORIES = list(CATEGORY_MAP.keys()) + ["Other"]

def classify_complaint(row: dict) -> dict:
    """
    Classify a single raw complaint description into category and priority according to UC-0A rules.
    Skills: classify_complaint
    """
    complaint_id = row.get("complaint_id", "N/A")
    description = str(row.get("description", "")).strip()
    
    # RICE Context: Information strictly from description.
    # Skills Error Handling: Missing/Empty descriptions
    if not description:
        return {
            "complaint_id": complaint_id,
            "category": "Other",
            "priority": "Low",
            "reason": "Missing or empty description provided for classification.",
            "flag": "NEEDS_REVIEW"
        }

    desc_lower = description.lower()
    
    # RICE Enforcement: Priority check
    priority = "Standard"
    if any(keyword in desc_lower for keyword in SEVERITY_KEYWORDS):
        priority = "Urgent"

    # RICE Enforcement: Category taxonomy
    matched_categories = []
    reason_words = ""

    for category, keywords in CATEGORY_MAP.items():
        for kw in keywords:
            if kw in desc_lower:
                matched_categories.append(category)
                # Find the matched words for the reason citation (Rule: 2 consecutive words)
                match = re.search(rf"(\w+\s+{re.escape(kw)}|{re.escape(kw)}\s+\w+)", desc_lower)
                if match:
                    reason_words = match.group(0)
                else:
                    reason_words = kw
                break
    
    # RICE Enforcement: Ambiguity rule
    unique_matches = list(set(matched_categories))
    
    if len(unique_matches) == 1:
        category = unique_matches[0]
        flag = ""
        # Rule: Single sentence reason quoting at least two consecutive words
        reason = f"The description identifies a {category.lower()} issue by mentioning \"{reason_words}\"."
    elif len(unique_matches) > 1:
        category = "Other"
        flag = "NEEDS_REVIEW"
        reason = f"Multiple categories ({', '.join(unique_matches)}) apply equally to the description."
    else:
        category = "Other"
        flag = "NEEDS_REVIEW"
        reason = "The description does not match any predefined taxonomy with high confidence."

    return {
        "complaint_id": complaint_id,
        "category": category,
        "priority": priority,
        "reason": reason,
        "flag": flag
    }


def batch_classify(input_path: str, output_path: str):
    """
    Read input CSV, classify each row, write results CSV.
    Skills: batch_classify
    """
    if not os.path.exists(input_path):
        print(f"Error: Input file {input_path} not found.")
        return

    results = []
    
    try:
        with open(input_path, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    classified = classify_complaint(row)
                    results.append(classified)
                except Exception as e:
                    # Skills Error Handling: Catch and log row-level exceptions
                    print(f"Warning: Failed to process row {row.get('complaint_id', 'Unknown')}: {e}")
                    continue
        
        if not results:
            print("No rows were successfully processed.")
            return

        # Write results even if partial
        keys = results[0].keys()
        with open(output_path, mode='w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(results)
            
    except Exception as e:
        print(f"Critical error during batch processing: {e}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="UC-0A Complaint Classifier")
    parser.add_argument("--input",  required=True, help="Path to input CSV")
    parser.add_argument("--output", required=True, help="Path to write results CSV")
    args = parser.parse_args()
    
    batch_classify(args.input, args.output)
    print(f"Done. Results written to {args.output}")
