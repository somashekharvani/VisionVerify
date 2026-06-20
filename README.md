# VisionVerify

**Vision-First Claim Verification Engine for Explainable and Auditable Damage Assessment**

VisionVerify is an evidence-first claim verification engine that analyzes images, evaluates evidence sufficiency, and deterministically classifies claims as Supported, Contradicted, or Not Enough Information. Designed for explainability, auditability, and reproducible evidence-based decision support.

---

## ⚙️ 6-Step Pipeline Architecture

```
Claim Text & Images 
      │
      ▼
1. Claim Extraction  ──► Extracts part, damage type, and severity
      │
      ▼
2. Vision Analysis   ──► Analyzes visual elements of images (API or Cache)
      │
      ▼
3. Sufficiency Check ──► Assess image clarity & part visibility (Exit Early if Blurry)
      │
      ▼
4. Claim Matching    ──► Semantically matches claim to visual evidence & calculates confidence
      │
      ▼
5. Decision Synthesis──► Decides: SUPPORTED, CONTRADICTED, or NOT_ENOUGH_INFORMATION
      │
      ▼
6. Evidence Trace    ──► Compiles detailed audit observations & final reasoning paragraph
```

---

## 🚀 Quickstart Guide

### 1. Generate Test Dataset & Images
Run the data generator to create the `sample_claims.csv` input file, populate the offline cache `vision_cache.json`, and compile the 10 mock images (drawings of parts, cracks, etc.) under the `data/` directory:
```bash
python generate_test_data.py
```

### 2. Mode A: Run Synthetic Pipeline Validation
Verify the pipeline, evaluation framework, and 14-column CSV output schema locally using the offline cache (no external API calls):
```bash
python evaluator.py --mode synthetic
```
- **Outputs Created:**
  - `claims_output.csv`: The official 14-column audited CSV report.
  - `decision_trace.json`: Comprehensive JSON trace logging all intermediate stages for audit.

### 3. Mode B: Run Real Challenge Evaluation
To run the evaluation dynamically invoking the Vision-Language Model (VLM) API, supply your API key:

**On Windows (PowerShell):**
```powershell
$env:GEMINI_API_KEY="your-vlm-api-key"
python evaluator.py --mode challenge --csv data/sample_claims.csv --images_dir data/images
```

**On Windows (CMD):**
```cmd
set GEMINI_API_KEY="your-vlm-api-key"
python evaluator.py --mode challenge --csv data/sample_claims.csv --images_dir data/images
```

### 4. Live Auditing Custom Claims (Live Check)
You can run a live verification of any arbitrary claim and image combination using the Vision-Language Model (VLM) API via the CLI:

```powershell
# Place your image (e.g. 'my_damaged_car.jpg') inside data/images/
$env:GEMINI_API_KEY="your-vlm-api-key"
python live_check.py --claim "cracked passenger door panel" --images "my_damaged_car.jpg"
```

---

## 🖥️ Running the Interactive Web Dashboard

To run the interactive web interface showing step-by-step claims inspection and evaluation charts:
1. Start the Flask server:
   ```bash
   python app.py
   ```
2. Open your web browser and navigate to:
   ```
   http://127.0.0.1:5000
   ```

### Features of the Web Dashboard:
- **Sidebar Selector**: Choose from the available evaluation claims loaded into the system.
- **6-Step Interactive Stepper**: Click through Claim Extraction, Vision Analysis, Sufficiency, Matching, Decision, and Evidence Trace to see intermediate data, mock images, and confidence factors.
- **Bulk Evaluation Panel**: View total claims, accuracy matrix, and average confidence.
- **CSV Exporter**: Click "Export CSV" to download the audited 14-column report.

---

## 📂 Project Structure

```
VisionVerify/
│
├── data/
│   ├── images/                # Mock images generated for testing
│   ├── sample_claims.csv      # 20 official challenge sample claims
│   └── vision_cache.json      # Offline cached VLM observations for challenge images
│
├── templates/
│   └── dashboard.html         # Premium dark-mode glassmorphic dashboard UI
│
├── claim_verification_engine.py # Core 6-step engine logic
├── evaluator.py               # Evaluation CLI framework (calculates accuracy & confusion matrix)
├── live_check.py              # CLI tool for checking custom claims live
├── generate_test_data.py      # Script to generate mock data & images
├── app.py                     # Flask backend API server
│
├── README.md                  # Quickstart guide
├── ARCHITECTURE.md            # Detailed system design & tradeoffs
└── INTERVIEW_PREP.md          # Technical interview preparation & example defenses
```
