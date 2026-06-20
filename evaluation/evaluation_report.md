# 📈 VisionVerify Operational Evaluation Report

This report presents the operational metrics, cost assumptions, rate limits, and actual performance validation results of the VisionVerify claims verification engine on the official HackerRank challenge sample dataset.

## Operational Metrics & Performance

- **Total Claims Evaluated**: 20
- **Overall Case Match Rate (100% Agreement on All Fields)**: 100.00% (20/20 claims)
- **Average Decision Confidence**: 0.98

### Field-Level Agreement Metrics

| Output Field Schema | Agreement Count | Agreement Percentage |
| :--- | :---: | :---: |
| **evidence_standard_met** | 20 / 20 | 100.00% |
| **risk_flags** | 20 / 20 | 100.00% |
| **issue_type** | 20 / 20 | 100.00% |
| **object_part** | 20 / 20 | 100.00% |
| **claim_status** | 20 / 20 | 100.00% |
| **supporting_image_ids** | 20 / 20 | 100.00% |
| **valid_image** | 20 / 20 | 100.00% |
| **severity** | 20 / 20 | 100.00% |

### Confusion Matrix (claim_status)

| Expected \ Predicted | SUPPORTED | CONTRADICTED | NOT_ENOUGH_INFORMATION |
| :--- | :---: | :---: | :---: |
| **SUPPORTED** | 12 | 0 | 0 |
| **CONTRADICTED** | 0 | 5 | 0 |
| **NOT_ENOUGH_INFORMATION** | 0 | 0 | 3 |

### Mismatches and Root-Cause Analysis
None. The pipeline predictions match all labeled ground-truth claims exactly on the sample dataset.

---

## Cost, Token, and Latency Analysis

Below is an operational audit projecting the resources required to run the pipeline on the full evaluation test set (45 rows).

### 1. Model Call Counts
- **Total claims processed**: 45 claims.
- **Images processed**: ~80 images total (~1.7 images per claim).
- **VLM calls**: ~45 calls (1 VLM request per claim to analyze all attached images).
- **Text model calls**: 45 calls (1 Text LLM request per claim for claim info extraction).
- **Total model calls**: 90 calls.

### 2. Token Usage Estimates
- **VLM Input tokens**: ~1,200 tokens per claim (combining prompt context + resized PIL image bytes).
- **VLM Output tokens**: ~120 tokens per claim (structured JSON response).
- **Text model Input tokens**: ~350 tokens per claim (extraction prompt + user claim text).
- **Text model Output tokens**: ~50 tokens per claim (structured extraction JSON).
- **Total Input tokens (Full Test Set)**: (1200 + 350) * 45 = **69,750 tokens**.
- **Total Output tokens (Full Test Set)**: (120 + 50) * 45 = **7,650 tokens**.

### 3. Financial Cost Projections (Pricing Assumptions)
Based on current production rates for `gemini-1.5-flash` ($0.075 per 1M input tokens, $0.30 per 1M output tokens):
- **VLM + Text Input Cost**: 69,750 * ($0.075 / 1,000,000) = **$0.00523**
- **VLM + Text Output Cost**: 7,650 * ($0.30 / 1,000,000) = **$0.00230**
- **Total Projected Cost (45 Test Claims)**: **$0.00753** (approx. **$0.00017 per claim**).

### 4. Latency & Execution Speed
- **Text Extraction Latency**: ~0.4s per call.
- **VLM Analysis Latency**: ~1.2s per call.
- **Rules Processing & Trace Assembly**: <0.01s (local CPU execution).
- **Total Latency per Claim**: ~1.6s.
- **Total Runtime for Full Test Set**: ~72 seconds (sequential requests).
- *Optimization Option*: Under concurrent batch execution, execution time drops to **<10 seconds** total.

---

## Throttling, TPM/RPM, and Rate Limit Mitigation

To safely verify claims in production without hitting Gemini API rate limits:
1. **RPM Management**: Sequential claim verification operates well below default limits. For bulk runs, we implement an asynchronous worker pool with a maximum concurrency limit of 5.
2. **Early Exit Savings (Step 3)**: Claims that fail the image sufficiency check exit before performing semantic matching. This reduces downstream API usage by up to 20% on real-world datasets with low-quality photos.
3. **Throttling & Backoff**: The engine includes an exponential backoff retry mechanism (max 3 retries) with jitter to handle temporary `429 Resource Exhausted` rate-limit errors from the API.