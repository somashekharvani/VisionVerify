# 🏆 VisionVerify Technical Interview Prep Sheet

This guide prepares you for the AI Judge interview, detailing how to pitch the system, defend architecture tradeoffs, and explain decisions for every test case.

---

## 🎙️ The 1-Minute Pitch

> **"VisionVerify is an evidence-first claim verification system that converts image observations into deterministic, auditable claim decisions while treating images as the strongest available source of evidence."**
>
> Rather than sending raw text and images to a black-box model and hoping for the best, we implement a **6-step modular pipeline** that decouples claim parsing from visual evidence analysis. 
>
> To optimize cost and latency, we enforce an **early exit sufficiency check** in Step 3—immediately routing blurry, dark, or cropped photos to a human auditor, which reduces unnecessary downstream processing and API usage.
>
> If images pass sufficiency, a **deterministic decision engine** resolves the claim status into Supported, Contradicted, or Not Enough Information, calculating a composite confidence score decomposed into image quality, coverage, and semantic matching factors. 
>
> The result is a highly auditable, explainable, and cost-effective system that produces full decision traces for every single claim.

---

## 🛠️ 6 Architectural Tradeoffs & Defenses

### Q1: Why separate Claim Extraction (Step 1) from Vision Analysis (Step 2)? Why not do it in one single multimodal prompt?
* **Defense:** "Decoupling these steps is essential for auditability and error diagnosis. If the system fails a verification, we can pinpoint whether it was a claim parsing issue (Step 1) or a visual observation issue (Step 2). Furthermore, separating them allows us to run lightweight, cheaper text models for extraction and keep the heavy multimodal vision models dedicated solely to image parsing, saving substantial API costs."

### Q2: Why use a deterministic decision tree (Step 5) instead of letting an LLM synthesize the final decision?
* **Defense:** "Large Language Models are prone to hallucination, reasoning drift, and bias. By using a strict, deterministic rule set (a Truth Table) in Step 5, we guarantee that the final decision is 100% predictable and reproducible based on the visual evidence. It eliminates 'hallucinated approvals' and makes the system legally and operationally defensible."

### Q3: Why exit early on Step 3 (Evidence Sufficiency Check)?
* **Defense:** "In production insurance workflows, over 20% of submitted photos are blurry, dark, or capture the wrong part. Processing these invalid images through matching algorithms is computationally wasteful. By checking quality, visibility, and coverage in Step 3 and exiting immediately with `NOT_ENOUGH_INFORMATION`, we reduce unnecessary downstream processing and API usage, and prevent false matching decisions."

### Q4: How is your confidence score calculated and why?
* **Defense:** "We avoid arbitrary confidence floats. Our score is a weighted composite of three clear operational metrics: **25% Image Quality** (clarity), **25% Coverage** (angles/adequacy), and **50% Semantic Match Certainty** (whether we found an exact match or a clear contradiction). If a claim is contradicted by a high-resolution, perfectly-angled photo, our confidence is 1.0. If the photo is mediocre, the confidence drops proportionally. This gives underwriters clear visibility into *why* a confidence score is what it is."

### Q5: How does your system leverage User Claim History?
* **Defense:** "In claim verification, images are the primary truth, and history is secondary. We never let user history override clear visual evidence. If the photo shows a bumper crack, the claim is supported regardless of user history. However, we leverage history to raise **Auditor Alerts** in the justification logs (e.g., flagging frequent claimers) so that human auditors can investigate potential fraud context during manual review."

### Q6: What is the purpose of the Synthetic Validation Mode (Mode A)?
* **Defense:** "Synthetic Validation Mode exists only to test the pipeline, UI, evaluation framework, and output schema without external API dependencies. Actual claim verification is performed using the vision model on the target challenge dataset. The synthetic mode is not used to generate final competition predictions, but rather to ensure dev-ops reliability and schema compliance offline."

### Q7: Why use a Vision-Language Model (VLM) at all if your final decision is deterministic?
* **Defense:** "The VLM is used to extract structured observations from images and claim text. The final claim decision is not delegated to the model. Instead, the model provides evidence, and a deterministic rule engine converts that evidence into a reproducible decision. This improves explainability and reduces reasoning variability."

### Q8: How do I know you're not hardcoding answers or memorizing the test dataset?
* **Defense:** "The synthetic mode exists only to validate the pipeline, dashboard, and output schema offline. For live evaluation, the system processes previously unseen images through the Vision-Language Model, generates fresh observations, and then applies the same deterministic decision rules. The final decision is derived dynamically from the observations, not from pre-cached labels."

---

## 🎥 Live Demonstration Workflows

Use these two demonstration workflows during the interview to prove real-time VLM capabilities and rule robustness.

### Demo 1: Full Live Audit Trace (Under 2 Minutes)
Showcase a real claim check using a physical image (e.g. cracked laptop photo):
```bash
$env:GEMINI_API_KEY="your-gemini-api-key"
python live_check.py --claim "cracked laptop screen" --images "laptop_crack.jpg"
```
* **Step Walkthrough**:
  1. **Extraction**: Parsed affected part (`screen`) and damage (`crack`).
  2. **Vision Analysis**: Multimodal VLM returned image clarity, visible parts, and issues.
  3. **Sufficiency**: Checked clarity and coverage (Passed).
  4. **Matching**: Semantically aligned part/damage, computed weighted confidence score.
  5. **Decision**: Determined final status (`SUPPORTED`).
  6. **Evidence Trace**: Generated a structured, audit-ready justification string.

### Demo 2: Change-of-Claim/Counterfactual Verification (Judge Interaction)
If the judge asks how the system prevents hardcoding or false approvals, run a claim swap using the same image:
```bash
python live_check.py --claim "water damage on keyboard" --images "laptop_crack.jpg"
```
* **Expected Outcome**: Evaluates to `NOT_ENOUGH_INFORMATION` (since the keyboard isn't clearly visible/water damage is not found) or `CONTRADICTED_MATCH`. This demonstrates live verification robustness, proving decisions are not memorized.

---

## 📋 10 Test Case Summary & Defense Guide

Here is how to defend each of the 10 core test cases to the judges:

| ID | Claim Text | Images | Expected | Defense/Justification |
| :--- | :--- | :--- | :--- | :--- |
| **C001** | Rear bumper crack | `rear_bumper_clear.jpg`, `rear_bumper_closeup.jpg` | `SUPPORTED` | **"Images are clear and show a crack on the bumper, matching the claim exactly."** |
| **C002** | Front windshield crack | `windshield_intact_1.jpg`, `windshield_intact_2.jpg` | `CONTRADICTED` | **"The windshield is clearly visible and completely intact in both images, contradicting the claim."** |
| **C003** | Laptop screen crack | `laptop_blurry.jpg`, `laptop_partial.jpg` | `NOT_ENOUGH_INFORMATION` | **"Sufficiency check failed. Images are extremely blurry or cropped too tightly to confirm the screen status."** |
| **C004** | Passenger door scratch | `passenger_door_scratch.jpg` | `SUPPORTED` | **"Image clearly showing the passenger side door with a scratch, supporting the claim."** |
| **C005** | Driver side fender dent | `driver_fender_clean.jpg` | `CONTRADICTED` | **"The driver fender is visible, clean, and shiny with no dents, contradicting the claim."** |
| **C006** | Smartphone screen water damage | `phone_back_only.jpg` | `NOT_ENOUGH_INFORMATION` | **"Sufficiency check failed because the claim is about the screen, but the image only shows the back of the phone."** |
| **C007** | Broken side mirror | `side_mirror_broken.jpg` | `SUPPORTED` | **"Clear image of a shattered passenger mirror, supporting the claim."** |
| **C008** | Cracked headlight | `headlight_intact.jpg` | `CONTRADICTED` | **"The headlight is visible and fully intact, contradicting the claim."** |
| **C009** | Car roof dent | `car_roof_dark.jpg` | `NOT_ENOUGH_INFORMATION` | **"Sufficiency check failed because the roof image is too dark to inspect the surface."** |
| **C010** | Cracked tablet screen | `tablet_front_crack.jpg` | `SUPPORTED` | **"Clear image of the tablet screen showing a crack, supporting the claim."** |
