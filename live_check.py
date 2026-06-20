import os
import sys
import json
import argparse
from claim_verification_engine import ClaimVerificationEngine

def main():
    parser = argparse.ArgumentParser(description="VisionVerify Live Claim Audit CLI")
    parser.add_argument(
        "--claim", 
        required=True, 
        help="Text description of the claim (e.g., 'cracked front windshield')"
    )
    parser.add_argument(
        "--object",
        choices=["car", "laptop", "package"],
        required=True,
        help="Type of the claimed object ('car', 'laptop', or 'package')"
    )
    parser.add_argument(
        "--images", 
        required=True, 
        help="Comma-separated filenames of images located in the images directory (e.g., 'windshield_crack.jpg')"
    )
    parser.add_argument(
        "--images_dir", 
        default="data/images", 
        help="Path to the directory containing claim images"
    )
    parser.add_argument(
        "--api_key", 
        default=os.environ.get("GEMINI_API_KEY", None), 
        help="Gemini API Key (overrides env variable)"
    )
    args = parser.parse_args()

    # Verify API key is present
    api_key = args.api_key
    if not api_key:
        print("ERROR: GEMINI_API_KEY environment variable or --api_key parameter is required for live checking.")
        sys.exit(1)

    print("=" * 60)
    print("VISIONVERIFY: LIVE CLAIM VERIFICATION AUDIT")
    print(f"Claim Text: '{args.claim}'")
    print(f"Object Type: {args.object}")
    print(f"Images: {args.images}")
    print(f"Images Dir: {args.images_dir}")
    print("=" * 60)

    # Initialize Engine in Challenge (Live API) Mode
    engine = ClaimVerificationEngine(api_key=api_key)

    # Run pipeline
    print("\nExecuting 6-step verification pipeline live...")
    try:
        trace = engine.process_claim(
            claim_id="LIVE_CLAIM",
            user_id="LIVE_USER",
            user_claim=args.claim,
            claim_object=args.object,
            images_str=args.images,
            images_dir=args.images_dir
        )
    except Exception as e:
        print(f"Pipeline execution failed: {e}")
        sys.exit(1)

    # Output details of intermediate steps
    print("\n" + "-"*20 + " PIPELINE AUDIT TRAIL " + "-"*20)
    
    print("\n[Step 1: Claim Extraction]")
    print(json.dumps(trace["claim_extraction"], indent=2))

    print("\n[Step 2: Vision Analysis (Live Gemini API Output)]")
    print(json.dumps(trace["vision_analysis"], indent=2))

    print("\n[Step 3: Evidence Sufficiency Check]")
    print(f"Sufficient: {trace['evidence_sufficiency']['sufficient']}")
    print(f"Reason: {trace['evidence_sufficiency']['reason']}")

    print("\n[Step 4: Claim-Image Matching]")
    print(f"Match Type: {trace['matching']['match_type']}")
    print(f"Confidence Score: {trace['decision']['confidence']}")
    print(f"Confidence Level: {trace['decision']['confidence_level']}")
    print("Factors:", trace["decision"]["confidence_factors"])

    print("\n[Step 5: Decision Synthesis]")
    print(f"Claim Status: {trace['decision']['claim_status']}")

    print("\n[Step 6: Supporting Evidence Trace]")
    print("Observations:")
    for obs in trace["evidence_trace"]["observations"]:
        print(f"  - {obs}")
    print(f"\nFinal Reasoning:\n{trace['evidence_trace']['decision_reasoning']}")
    print("-" * 62)

if __name__ == "__main__":
    main()
