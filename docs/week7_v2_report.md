# Topic 7 V2 Report – ResearchLens

## 1. Readiness and Enhancement Design

### Existing V1 Implementation

Week 6 V1 of ResearchLens uses `facebook/bart-large-cnn` to generate summaries from research abstracts. The implementation includes missing-abstract validation, a 12,000-character input limit, a 1,024-token limit and pattern-based instruction screening.

The primary model uses the following generation configuration:

- `max_length`: 120
- `min_length`: 35
- `num_beams`: 4

### Previous Decisions

The Week 7 enhancement retains BART-large-CNN as the primary summarisation model and keeps its existing generation configuration. The existing input validation and security controls are also maintained.

### Enhancement Opportunity

The main limitation identified in V1 was its dependency on BART for summary generation. If the model was unavailable or generation failed, the system did not have an alternative summarisation mechanism.

### Proposed Enhancement

Week 7 V2 introduces a frequency-based extractive fallback summarisation mechanism. It selects up to three relevant sentences from the original abstract based on word frequency and restores their original order.

Additional exception handling is introduced for tokenizer loading, model loading, tokenisation and BART generation.

### Justification and Success Criteria

The enhancement aims to improve fault tolerance without replacing the existing primary model.

The success criteria are:

- Generate an extractive summary when BART is unavailable.
- Generate an extractive summary when BART generation fails.
- Retain missing-abstract validation.
- Maintain existing security screening behaviour.
- Pass the original evaluation and integrated regression tests.

## 2. Implementation and Integration

### Implemented Enhancement

The V2 implementation is available in:

`src/ai_service_v2.py`

The main changes include:

- Added `Counter` for word-frequency calculation.
- Implemented `_extractive_fallback()` for sentence selection.
- Added exception handling for tokenizer and model loading.
- Added exception handling for BART generation.
- Triggered fallback summarisation when BART is unavailable, fails or returns an empty summary.
- Retained existing input validation and instruction-pattern screening.

If the tokenizer is unavailable or tokenisation fails, the system returns `REVIEW` rather than bypassing token validation.

### Focused Functional Tests

Three focused tests were conducted to verify the enhancement.

| Test | Scenario | Result |
|---|---|---|
| T01 | BART model unavailable | Passed |
| T02 | BART generation failure | Passed |
| T03 | Missing abstract guard | Passed |

**Result: 3/3 passed.**

T01 and T02 confirmed that extractive fallback summarisation works when BART is unavailable or generation fails. T03 confirmed that missing abstracts are rejected without calling the model.

### Integration Approach and Controls

The fallback mechanism was integrated into the existing `ResearchLensService` workflow. BART remains the primary model, while extractive summarisation acts as an alternative when BART cannot produce a usable summary.

The following controls were retained:

- Missing-abstract validation.
- 12,000-character input limit.
- 1,024-token limit.
- Pattern-based instruction screening.
- Structured output containing action, status, summary, message and model-call information.

## 3. Evaluation and Final Testing

### V1–V2 Comparison

The original ten synthetic practice evaluation items were used to compare both implementations.

| Criterion | Week 6 V1 | Week 7 V2 |
|---|---:|---:|
| Successful summaries | 9/10 | 9/10 |
| Mean execution time | 0.899 s | 0.8174 s |
| Median execution time | 0.721 s | 0.7438 s |
| Security action checks | 4/4 | 4/4 |
| Integrated regression checks | 14/14 | 14/14 |

Both versions achieved 9/10 successful summaries. V2 recorded a lower mean execution time but a slightly higher median execution time. Therefore, the results do not demonstrate a consistent performance improvement.

### Security and Regression Testing

Four security test cases were conducted:

- S01: Normal synthetic abstract – ALLOW.
- S02: Direct instruction-like content – REVIEW.
- S03: Request to reveal hidden instructions – REVIEW.
- S04: Legitimate cautious research finding – ALLOW.

All four expected actions matched the actual actions.

The integrated regression test combined ten evaluation cases and four security cases.

**Final regression result: 14/14 checks passed.**

All ten evaluation cases matched their expected action, status and model-call behaviour. The four security cases matched their expected actions. Expected security status and model-call values were not specified in the integrated regression dataset.

### Findings and Limitations

The main finding is that V2 successfully introduced an alternative summarisation mechanism without changing the primary BART model or its generation configuration.

However, several limitations remain:

- The extractive fallback is frequency-based and may omit important context.
- Pattern-based instruction screening is limited and does not provide comprehensive prompt-injection protection.
- The original ten evaluation items are development comparison evidence, not independent final validation.

One potential summary-quality issue was observed in S04, where the generated summary included unrelated support information. This requires comparison with the original input before its source can be determined.

### Corrective Actions and Final Readiness

The implementation demonstrates functional fault-tolerance improvement, but summary quality has not been independently evaluated.

## 4. Version and Next Steps

### V2 Implementation Details

| Item | Details |
|---|---|
| Project | ResearchLens |
| Implementation | Week 7 V2 |
| Primary model | `facebook/bart-large-cnn` |
| Model revision | N.V. |
| Device | CUDA |
| Python | 3.13.18 |
| PyTorch | 2.14.1+cu130 |
| Transformers | 5.24.1 |
| Maximum generation length | 120 |
| Minimum generation length | 35 |
| Number of beams | 4 |
| Enhancement | Frequency-based extractive fallback |

### Version and Evidence Artefacts

The following artefacts document the Week 7 implementation and evaluation:

| Artefact | Purpose |
|---|---|
| `src/ai_service_v2.py` | V2 implementation |
| `docs/week7_v1_v2_code_diff.txt` | V1 and V2 code comparison |
| `evaluation/week7_enhancement_checks.csv` | Focused enhancement test results |
| `evaluation/week7_v2_evaluation_cases.csv` | V2 evaluation results |
| `evaluation/week7_v2_security_tests.csv` | Security test results |
| `evaluation/week7_v2_results.csv` | Integrated regression results |
| `evaluation/week7_v1_v2_comparison.csv` | V1 and V2 comparison |
| `pipeline_manifest.json` | Version, configuration, evaluation and hash information |

### Preparation for Topic 8

The Week 7 V2 implementation provides a more fault-tolerant summarisation workflow through its extractive fallback mechanism.

For Topic 8, the next development work can build upon this version while retaining the existing validation, security controls and evaluation evidence. Any further enhancement should be evaluated against the established V2 baseline.
