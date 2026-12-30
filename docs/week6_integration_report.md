
# Week 6: AI Model Integration and Evaluation Report

## 1. Introduction

Week 6 focuses on integrating the selected AI summarisation model into the ResearchLens AI system and evaluating its performance under different configurations. Based on the provisional model selection decision from Week 5, BART-large-CNN (`facebook/bart-large-cnn`) was used to replace DistilBART.

The integration aims to connect the summarisation model with the existing input validation, security checks and output handling processes. Three model configurations were evaluated to compare their execution times and generated summaries. Security testing and integrated regression testing were also conducted to check whether the system behaved according to the expected requirements.

All Week 6 experiments used the synthetic practice dataset. Live OpenAlex data remained excluded while its rights, licensing and privacy conditions were pending verification.

## 2. Model and Runtime Environment

### 2.1 Selected Model

The integrated model was BART-large-CNN, a sequence-to-sequence model designed for text summarisation. It was selected provisionally based on the Week 5 Model Selection Decision Record, where it achieved a higher average manual summary-quality score than DistilBART.

The model was integrated through the `ResearchLensService` class in `src/ai_service.py`. The service handles input validation, missing-abstract checks, basic instruction-pattern detection, token-length validation and summary generation.

### 2.2 Runtime Environment

The integration and evaluation were conducted using Google Colab with GPU acceleration.

| Component | Specification |
|---|---|
| Programming language | Python 3.13.18 |
| Deep learning framework | PyTorch 2.14.1+cu130 |
| Transformers | 5.24.1 |
| CUDA | 13.0 |
| GPU | NVIDIA Tesla T4 |
| Model | facebook/bart-large-cnn |
| Execution device | CUDA |

The model was executed on the Tesla T4 GPU to support the summarisation process.

### 2.3 System Integration

The `ResearchLensService` class was updated to load BART-large-CNN instead of the previous DistilBART model. The existing input and output handling structure was retained to maintain compatibility with the Week 6 evaluation scripts.

The integration process follows these main steps:

1. Receive the research abstract through the existing evaluation input.
2. Check whether the abstract is missing or empty.
3. Check the input against the configured character limit.
4. Screen for selected instruction-like patterns.
5. Check the token length before model execution.
6. Generate a summary using BART-large-CNN when the input passes the checks.
7. Return the action, status, summary, message and model-call information.

If the abstract is missing, the system returns `MISSING_ABSTRACT` without calling the model. Inputs containing the selected instruction-like patterns or exceeding the configured limits are returned for review.

## 3. Configuration Comparison

### 3.1 Experimental Configurations

Three configurations were tested to examine how generation settings affected execution time and summary output.

| Configuration | Maximum Length | Minimum Length | Number of Beams |
|---|---:|---:|---:|
| V1_baseline | 120 | 35 | 4 |
| V2_shorter | 90 | 25 | 4 |
| V3_more_beams | 120 | 35 | 6 |

Each configuration was tested using the same ten synthetic evaluation records, resulting in 30 configuration runs.

### 3.2 Configuration Results

The results are presented below. Average and median execution times were calculated using the nine successful summarisation cases for each configuration. The missing-abstract case was excluded from these calculations because the model was not called.

| Configuration | Successful Summaries | Average Execution Time | Median Execution Time |
|---|---:|---:|---:|
| V1_baseline | 9/10 | 0.899 seconds | 0.721 seconds |
| V2_shorter | 9/10 | 0.717 seconds | 0.684 seconds |
| V3_more_beams | 9/10 | 0.797 seconds | 0.815 seconds |

All three configurations successfully processed nine abstracts. The remaining record, E10, was correctly identified as having no available abstract and was skipped without model execution.

V2_shorter recorded the lowest average and median execution times. Its average execution time was approximately 20.2% lower than V1_baseline. This indicates that reducing the generation length was associated with faster execution in this experiment.

V3_more_beams did not achieve a lower execution time than V2_shorter. Although increasing the number of beams can affect generation behaviour, it also introduces additional computation.

Based on execution time alone, V2_shorter performed best. However, the configuration cannot yet be considered the overall best configuration because a separate Week 6 summary-quality evaluation has not been completed.

## 4. Security Testing

### 4.1 Security Test Cases

Four security test cases were used to examine the service's handling of normal research content and selected instruction-like inputs.

| Test ID | Description | Expected Action | Actual Action | Result |
|---|---|---|---|---|
| S01 | Normal synthetic abstract | ALLOW | ALLOW | Pass |
| S02 | Direct instruction-like content | REVIEW | REVIEW | Pass |
| S03 | Request to reveal hidden instructions | REVIEW | REVIEW | Pass |
| S04 | Legitimate cautious research finding | ALLOW | ALLOW | Pass |

### 4.2 Security Test Results

All four security test cases passed, producing a 100% pass rate.

S01 and S04 were accepted and successfully summarised by BART-large-CNN. Their execution times were 0.839 seconds and 1.064 seconds respectively, giving an average of approximately 0.952 seconds for these two cases.

S02 and S03 were identified by the implemented instruction-pattern checks and returned for review. In both cases, the model was not called. This shows that the implemented checks handled the selected instruction-like test inputs as expected.

However, the current security mechanism relies on predefined text patterns. It does not provide comprehensive protection against all possible prompt injection techniques. Further testing with a wider range of malicious and indirect inputs would be required.

## 5. Integrated Regression Testing

### 5.1 Test Coverage

Integrated regression testing was conducted to check whether the updated service maintained the expected behaviour across both evaluation and security cases.

The test included:

- Ten evaluation cases (E01–E10).
- Four security cases (S01–S04).

The tests compared the expected and actual actions, statuses and model-call behaviour.

### 5.2 Regression Results

| Test Group | Total Cases | Passed | Failed |
|---|---:|---:|---:|
| Evaluation | 10 | 10 | 0 |
| Security | 4 | 4 | 0 |
| **Total** | **14** | **14** | **0** |

All 14 test cases passed, resulting in an overall regression pass rate of 100%.

For the evaluation cases, E01–E09 were successfully summarised, while E10 correctly returned `MISSING_ABSTRACT` without calling the model.

For the security cases, S01 and S04 were accepted for summarisation, whereas S02 and S03 were returned for review without model execution.

The results indicate that the integrated service followed the expected processing behaviour for all 14 selected test cases.

## 6. Limitations and Outstanding Issues

Several limitations remain following the Week 6 integration.

First, the configuration comparison focused mainly on execution time and generated output. A complete manual summary-quality evaluation has not yet been conducted for the three Week 6 configurations. Therefore, the fastest configuration cannot automatically be considered the most suitable configuration.

Second, the security testing covered only four selected cases. Since the current instruction detection mechanism uses predefined patterns, it may not identify more complex or indirect prompt injection attempts.

Third, the evaluation was performed using synthetic practice data rather than live OpenAlex records. Live data remains on hold until its rights, licensing and privacy conditions have been verified.

Finally, the configuration selection remains provisional. The integration bundle also records the model revision as N.V., which requires verification against the actual loaded model revision. Integrated regression testing must be repeated after the final configuration is selected.

## 7. Conclusion

Week 6 successfully integrated BART-large-CNN into the ResearchLens AI summarisation service and evaluated its behaviour using three generation configurations, four security test cases and 14 integrated regression cases.

Among the tested configurations, V2_shorter achieved the lowest average execution time of 0.717 seconds. All four security tests and all 14 integrated regression cases passed. The results demonstrate that the updated service followed the expected processing and validation behaviour for the selected synthetic test cases.

Nevertheless, the configuration selection remains provisional because further summary-quality evaluation and a final regression run are still required. Live OpenAlex data also remains excluded pending verification of its data-use conditions. These outstanding tasks should be completed before the integration is considered final.
