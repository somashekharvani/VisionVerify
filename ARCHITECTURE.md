# 🏛️ VisionVerify Architecture & Design Documentation

This document describes the technical details, design choices, and algorithms underlying the VisionVerify claims verification engine.

---

## 1. Design Principles

### Principle 1: Images as Primary Source of Truth
The claim description is an assertion; the images represent the physical evidence. The engine will never approve a claim unless there is visible corroborating evidence. If the claimed area is clearly visible and appears intact, the claim may be classified as `CONTRADICTED`.

### Principle 2: Strict Audit Trails (Explainability First)
Decisions cannot be a black-box. Every claim run through the pipeline yields a detailed JSON trace logging the intermediate state of all 6 steps. This trace maps directly into the `justification` column of the output CSV for transparency.

### Principle 3: Cost-Effectiveness & API Efficiency (Early Exit)
Invoking large multi-modal models is expensive and slow. If the images provided are blurry or fail basic sufficiency tests (e.g. correct part is not visible), the pipeline exits early in **Step 3 (Evidence Sufficiency Check)** returning `NOT_ENOUGH_INFORMATION`. This avoids performing semantic matching or calling downstream APIs.

---

## 2. 6-Step Engine Pipeline

### Step 1: Claim Extraction
- **Input:** User claim text.
- **Output:** Parsed JSON detailing `object_part` (normalized string), `issue_type` (normalized string), and `severity` (low, medium, high).
- **Fallback:** RegEx-based token matching parses key parts and damage types if offline or API is disabled.

### Step 2: Vision Analysis
- **Input:** List of image paths.
- **Output:** List of vision results (clarity, visible parts, visible issues, damage extent, coverage adequacy).
- **Fallback:** Offline JSON cache (`vision_cache.json`) lookup.

### Step 3: Evidence Sufficiency Check
- **Rule 1 (Quality):** If all images have `image_clarity` == "poor", fail sufficiency.
- **Rule 2 (Coverage):** If the extracted `object_part` is not in the list of `visible_parts` of any image, fail sufficiency.
- **Rule 3 (Adequacy):** If all images have `coverage_adequate` == False, fail sufficiency.
- **Action:** If any rule fails, exit pipeline early with `NOT_ENOUGH_INFORMATION`.

### Step 4: Claim-Image Matching
- **Logic:** Compare extracted claim info with vision analysis.
  - If claimed part is visible and has the claimed damage type -> `SUPPORTED_MATCH`.
  - If claimed part is visible and has a different damage type -> `PARTIAL_MATCH`.
  - If claimed part is visible but has NO damage or is intact -> `CONTRADICTED_MATCH`.
  - If claimed part is not visible -> `NO_MATCH`.

### Step 5: Decision Synthesis
The final status is determined using a deterministic truth table:

| Sufficiency | Match Type | Claim Status | Explanation |
| :--- | :--- | :--- | :--- |
| **False** | Any | `NOT_ENOUGH_INFORMATION` | Images are blurry, cropped, or do not show the part. |
| **True** | `SUPPORTED_MATCH` | `SUPPORTED` | Visible evidence matches claim. |
| **True** | `CONTRADICTED_MATCH` | `CONTRADICTED` | Part is clearly visible and undamaged (or has unrelated damage). |
| **True** | `PARTIAL_MATCH` | `NOT_ENOUGH_INFORMATION` | Ambiguous damage type matches, requires human auditor review. |
| **True** | `NO_MATCH` | `NOT_ENOUGH_INFORMATION` | Unable to align part. |

### Step 6: Evidence Trace
Formats audit trail details into a readable block containing:
- **Observations:** An array of facts parsed per image.
- **Supporting Images:** A list of images that verified the claim.
- **Reasoning:** A structured summary explanation for the CSV.

---

## 3. Confidence Scoring Algorithm

Confidence is calculated as a composite score from three independent factors (each graded 0.0 to 1.0):

$$\text{Confidence} = 0.25 \times \text{Image Quality} + 0.25 \times \text{Coverage} + 0.50 \times \text{Semantic Match Certainty}$$

### Factor Gradients:
1. **Image Quality ($Q_i$):** Graded by image clarity. `good` = 1.0, `mediocre` = 0.6, `poor` = 0.2.
2. **Coverage ($C_o$):** Graded by visibility angles. `True` = 1.0, `False` = 0.4.
3. **Semantic Match Certainty ($M_s$):** Graded by decision certainty. `SUPPORTED_MATCH` = 1.0, `CONTRADICTED_MATCH` = 0.9, `PARTIAL_MATCH` = 0.5, `NO_MATCH` = 0.2.
