import os
import csv
import json
from flask import Flask, jsonify, request, send_file, render_template_string
from claim_verification_engine import ClaimVerificationEngine

app = Flask(__name__)
app.config["SECRET_KEY"] = "vision-verify-secret-key-192837"

# Resolve directories
DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)

# Initialize engine
engine = ClaimVerificationEngine(
    api_key=os.environ.get("GEMINI_API_KEY", None), 
    cache_path=os.path.join(DATA_DIR, "vision_cache.json")
)

def load_claims_from_csv():
    csv_path = os.path.join(DATA_DIR, "sample_claims.csv")
    if not os.path.exists(csv_path):
        return []
    claims = []
    with open(csv_path, mode="r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader):
            # Synthesize virtual Case ID if missing
            if "claim_id" not in row:
                row["claim_id"] = f"Case_{idx+1:03d}"
            # Ensure images is populated from image_paths
            if "images" not in row and "image_paths" in row:
                row["images"] = row["image_paths"]
            # Ensure expected_status is mapped from claim_status
            if "expected_status" not in row and "claim_status" in row:
                row["expected_status"] = row["claim_status"]
            claims.append(row)
    return claims

# UI Dashboard Route
@app.route("/")
def index():
    template_path = os.path.join("templates", "dashboard.html")
    if os.path.exists(template_path):
        with open(template_path, "r", encoding="utf-8") as f:
            content = f.read()
        return render_template_string(content)
    return "Dashboard template not found in templates/dashboard.html", 404

# GET all claims
@app.route("/api/claims", methods=["GET"])
def get_claims():
    claims = load_claims_from_csv()
    return jsonify(claims)

# POST verify single claim
@app.route("/api/verify", methods=["POST"])
def verify_claim():
    data = request.get_json() or {}
    claim_id = data.get("claim_id")
    if not claim_id:
        return jsonify({"error": "claim_id is required"}), 400

    claims = load_claims_from_csv()
    target_claim = None
    for c in claims:
        if c["claim_id"] == claim_id:
            target_claim = c
            break

    if not target_claim:
        return jsonify({"error": f"Claim {claim_id} not found"}), 404

    # Process claim using pipeline (matching process_claim signature in engine)
    trace = engine.process_claim(
        claim_id=target_claim["claim_id"],
        user_id=target_claim["user_id"],
        user_claim=target_claim["user_claim"],
        claim_object=target_claim["claim_object"],
        images_str=target_claim["images"],
        images_dir=os.path.join(DATA_DIR, "images")
    )
    return jsonify(trace)

# POST run bulk evaluation
@app.route("/api/evaluate", methods=["POST"])
def run_evaluation():
    claims = load_claims_from_csv()
    if not claims:
        return jsonify({"error": "No claims available for evaluation"}), 400

    traces = []
    correct = 0
    total = len(claims)
    
    # Track matrix using lowercase/uppercase case-insensitive mapping
    confusion = {
        "SUPPORTED": {"SUPPORTED": 0, "CONTRADICTED": 0, "NOT_ENOUGH_INFORMATION": 0},
        "CONTRADICTED": {"SUPPORTED": 0, "CONTRADICTED": 0, "NOT_ENOUGH_INFORMATION": 0},
        "NOT_ENOUGH_INFORMATION": {"SUPPORTED": 0, "CONTRADICTED": 0, "NOT_ENOUGH_INFORMATION": 0}
    }
    
    sum_conf = 0.0
    conf_count = 0
    
    # 14-column HackerRank Schema Headers
    output_headers = [
        "user_id", "image_paths", "user_claim", "claim_object", "evidence_standard_met",
        "evidence_standard_met_reason", "risk_flags", "issue_type", "object_part",
        "claim_status", "claim_status_justification", "supporting_image_ids", "valid_image", "severity"
    ]
    
    output_rows = []

    for idx, row in enumerate(claims):
        trace = engine.process_claim(
            claim_id=row["claim_id"],
            user_id=row["user_id"],
            user_claim=row["user_claim"],
            claim_object=row["claim_object"],
            images_str=row["images"],
            images_dir=os.path.join(DATA_DIR, "images")
        )
        traces.append(trace)
        
        expected = row.get("claim_status", row.get("expected_status", "")).strip().upper()
        predicted = trace["decision"]["claim_status"].strip().upper()
        conf = trace["decision"]["confidence"]
        
        if expected == predicted:
            correct += 1
            
        if expected in confusion and predicted in confusion[expected]:
            confusion[expected][predicted] += 1
            
        if conf is not None:
            sum_conf += conf
            conf_count += 1

        conf_str = f"{conf:.2f}" if conf is not None else ""
        conf_level = trace["decision"].get("confidence_level", "N/A")
        justification = (
            f"DECISION: {predicted}\n\n"
            f"CONFIDENCE LEVEL: {conf_level}\n\n"
            f"REASONING: {trace['evidence_trace']['decision_reasoning']}\n\n"
            f"OBSERVATIONS: {'; '.join(trace['evidence_trace']['observations'])}"
        )
        if trace["decision"]["confidence_factors"]:
            factors = trace["decision"]["confidence_factors"]
            justification += (
                f"\n\nCONFIDENCE FACTORS: image_quality={factors['image_quality']}, "
                f"coverage={factors['coverage']}, claim_match={factors['claim_match']}"
            )

        output_rows.append({
            "user_id": row["user_id"],
            "image_paths": row["images"],
            "user_claim": row["user_claim"],
            "claim_object": row["claim_object"],
            "evidence_standard_met": trace["evidence_standard_met"],
            "evidence_standard_met_reason": trace["evidence_standard_met_reason"],
            "risk_flags": trace["risk_flags"],
            "issue_type": trace["issue_type"],
            "object_part": trace["object_part"],
            "claim_status": predicted,
            "claim_status_justification": trace["claim_status_justification"],
            "supporting_image_ids": trace["supporting_image_ids"],
            "valid_image": trace["valid_image"],
            "severity": trace["severity"]
        })

    # Save outputs locally
    output_csv_path = os.path.join(DATA_DIR, "claims_output_web.csv")
    with open(output_csv_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=output_headers)
        writer.writeheader()
        writer.writerows(output_rows)

    with open(os.path.join(DATA_DIR, "decision_trace_web.json"), "w", encoding="utf-8") as f:
        json.dump(traces, f, indent=4)

    accuracy = (correct / total) * 100 if total > 0 else 0.0
    avg_conf = (sum_conf / conf_count) if conf_count > 0 else 0.0

    # Backwards compatibility: pack web output rows to include claim_id/expected_status for frontend cards list
    web_processed_rows = []
    for idx, row in enumerate(output_rows):
        orig_row = claims[idx]
        web_row = row.copy()
        web_row["claim_id"] = orig_row["claim_id"]
        web_row["expected_status"] = orig_row["expected_status"]
        web_processed_rows.append(web_row)

    return jsonify({
        "total": total,
        "accuracy": round(accuracy, 2),
        "average_confidence": round(avg_conf, 2),
        "confusion_matrix": confusion,
        "claims_processed": web_processed_rows
    })

# GET download generated CSV
@app.route("/api/download-csv", methods=["GET"])
def download_csv():
    web_csv = os.path.join(DATA_DIR, "claims_output_web.csv")
    eval_csv = "claims_output.csv"
    
    target = web_csv if os.path.exists(web_csv) else eval_csv
    if not os.path.exists(target):
        return jsonify({"error": "CSV file has not been generated yet. Run evaluation first."}), 404
        
    return send_file(target, as_attachment=True, download_name="claims_output.csv")

# GET serve mock images
@app.route("/images/<path:filename>")
def serve_image(filename):
    # Try looking in hackerrank challenge images first
    hr_path = os.path.join("hackerrank-orchestrate", "dataset", "images", filename)
    if os.path.exists(hr_path):
        return send_file(hr_path)
        
    # Try local cache images
    local_path = os.path.join(DATA_DIR, "images", filename)
    if os.path.exists(local_path):
        return send_file(local_path)
        
    return "Image not found", 404

if __name__ == "__main__":
    app.run(debug=True, port=5000)
