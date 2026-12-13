# ResearchLens — Model Selection Decision Record (MSDR)

**Version:** 1 (provisional; mini evaluation executed)  
**Date:** 12 December 2026  
**Owner:** Mun Weng Yann 
**Status:** **PROVISIONAL — synthetic mini evaluation executed 13 December 2026; not a final acceptance**  
**Project:** ResearchLens — AI Research Paper Discovery & Summarisation Assistant

> Evidence labels: **Observed** = supported by existing project artefacts or checked model documentation; **Inferred risk** = a plausible consequence, not a measured result; **N.V.** = not verified; **Not Tested** = no execution result is available.

## 1. Decision context and traceability

ResearchLens is a Python and Streamlit application intended to help undergraduate/postgraduate students and early-stage researchers discover academic papers and explore concise summaries of available abstracts. The V1 runtime academic data source is the OpenAlex Works API. The summarisation task is to produce a concise, faithful summary from an available English abstract. The original abstract and source link remain visible so that users can verify the source themselves.

Relevant Topic 2 requirements:
- **FR1:** keyword-based academic search using OpenAlex.
- **FR3:** display available paper metadata, including title, authors, publication year, citation count, DOI and source link.
- **FR4 / FR5:** display the available abstract and generate a concise summary from it; show the original abstract alongside the summary and source link.
- **FR6:** handle missing abstracts, empty results, API errors and summarisation errors with clear messages.
- **NFR4:** zero OpenAI API calls by the application (as recorded in the Topic 2 requirements version used for this decision).
- **RAI1 / RAI2 / RAI3:** preserve source traceability, label summaries as abstract-based, and do not generate a summary when an abstract is missing.

Architecture constraints from the Topic 2 ADRs:
- OpenAlex is the only runtime academic data source in V1 (ADR1).
- Summarisation is limited to available abstracts, not full-text papers (ADR2).
- A missing abstract must result in a clear message and no generated summary (ADR3).
- Use a local pretrained summarisation model with an extractive Python fallback if the model is unavailable or fails (ADR4).
- Display the summary with the original abstract and source link (ADR5).
- Use Streamlit for the V1 interface (ADR6).

Topic 3 data reference:
- **Audited prepared output:** `data/pipeline_v1/json/prepared_json.jsonl`
- **Matching manifest:** `data/pipeline_v1/json/pipeline_manifest.json`
- **Raw source snapshots:** `data/raw/s01_openalex.json` and `data/raw/s02_openalex.json`
- **Preparation pathway:** Pathway D — JSON/API.
- The pipeline extracts selected metadata and reconstructs available abstracts from OpenAlex `abstract_inverted_index`; records with missing abstracts are retained and flagged.

Topic 4 quality gate:
- **Decision:** HOLD for using the audited real OpenAlex records/abstracts as model-evaluation inputs until applicable data-use/content licensing and data-handling conditions are verified.
- **Observed audit evidence:** 20 records were checked; 20/20 passed the reported V1 and V2 structural/consistency checks; no duplicate OpenAlex IDs were found; title, publication year, DOI and reconstructed-abstract checks passed for the 20 checked records.
- **Observed limitation:** 8/20 records had no abstract; 12/20 had abstracts.
- **N.V.:** freshness/timeliness was not verified because no threshold was defined. At the time of the Week 4 audit, the applicable rights/sharing and privacy/data-handling questions remained unresolved.
- **Topic 5 consequence:** the 20-record real dataset and its abstracts are not used in this private evaluation specification or in any model run until the gate is reassessed. The evaluation items in `evaluation/week5_private_eval.json` are synthetic practice inputs, not OpenAlex records. Any result from them applies only to the synthetic task examples and cannot establish readiness on the real OpenAlex corpus.

Required model input/output contract:
- **Input:** one English abstract as plain text, with an explicit `abstract_available` check before inference.
- **Output:** a concise 2–3 sentence summary grounded only in the supplied abstract; no external retrieval; no new claims; preserve important methods, findings and limitations.
- **Missing abstract:** no summary; show an unavailable-abstract message and retain available metadata/source link.
- **Failure:** show a clear error/fallback state; do not present an extractive fallback as a neural-model output.

## 2. Build / buy / adopt / adapt position

| Path | Decision | Reason |
|---|---|---|
| Build a new summarisation model | Defer / not selected | Training a model from scratch is outside the project's time, data and compute scope. No approved task-specific training corpus has been established. |
| Buy / consume a hosted API | Not selected for V1 | The existing architecture requires local summarisation and NFR4 records zero OpenAI API calls. A hosted API would introduce provider handling, service terms, recurring cost and a changed architecture. |
| Adopt a pretrained model | Preferred approach | A pretrained local summarisation checkpoint is the least complex route that matches ADR4 and the current prototype. |
| Adapt / fine-tune | Defer | No governed, approved set of task-specific training examples or evidence of a persistent capability gap is available. Fine-tuning is not required for this lab and cannot resolve data-rights restrictions. |

The current approach is to **adopt** an existing pretrained model and keep the extractive Python fallback. Model prompting/generation settings may be configured consistently during evaluation, but no weight updates are proposed at this stage.

## 3. Candidate evidence

Three candidates for the same English abstract-summarisation task were identified. The model-card pages were checked on **12 December 2026**. The Hugging Face `main` branch is mutable; the exact revision used in an eventual run must be recorded in the execution log.

| Candidate | Exact model ID | Developer / task | Access path | Licence evidence | Test status |
|---|---|---|---|---|---|
| A | `sshleifer/distilbart-cnn-12-6` | DistilBART; text summarisation; English | Download/load pretrained weights locally through Transformers | Model page displays Apache-2.0 | Not Tested in this report |
| B | `facebook/bart-large-cnn` | Meta/Facebook BART; CNN/DailyMail summarisation; English | Download/load pretrained weights locally through Transformers | Model page displays MIT | Not Tested in this report |
| C | `google/pegasus-cnn_dailymail` | Google PEGASUS; CNN/DailyMail summarisation; English | Download/load pretrained weights locally through Transformers | Licence was not clearly established from the checked model-page evidence; N.V. pending verification | Not Tested in this report |

Official model documentation:
- Candidate A: https://huggingface.co/sshleifer/distilbart-cnn-12-6
- Candidate B: https://huggingface.co/facebook/bart-large-cnn
- Candidate C: https://huggingface.co/google/pegasus-cnn_dailymail

The model pages identify the candidates as summarisation models and provide Transformers loading guidance. Candidate A's page reports Apache-2.0; Candidate B's page reports MIT. Candidate C remains unresolved for the licence hard check in this record. Model-card benchmark results are not treated as directly comparable evidence for this project's research-abstract inputs.

## 4. Seven-axis comparison

| Engineering axis | A — DistilBART | B — BART-large-CNN | C — PEGASUS-CNN/DailyMail |
|---|---|---|---|
| Data privacy / provider handling | Local inference can avoid sending input text to a hosted inference API; local environment/storage controls still apply. **Observed capability; local configuration not tested.** | Same local inference route; local configuration not tested. | Same local inference route; local configuration not tested. |
| Lineage / transparency / licence | Public model page identifies model and Apache-2.0 licence. Exact revision to pin before execution. | Public model page identifies model and MIT licence. Exact revision to pin before execution. | Public model page identifies model; licence evidence not confirmed in this review. **N.V.** |
| Performance evidence | Summarisation task is documented; no project-specific score or latency measured. **Not Tested.** | Summarisation task is documented; no project-specific score or latency measured. **Not Tested.** | Summarisation task is documented; no project-specific score or latency measured. **Not Tested.** |
| Functionality required by architecture | English text summarisation; compatible in principle with abstract-to-summary task. Missing-abstract guard remains application logic. | English text summarisation; compatible in principle. Missing-abstract guard remains application logic. | English text summarisation; compatible in principle. Missing-abstract guard remains application logic. |
| Control / deployment flexibility | Open-weight local loading through Transformers; local device and generation settings can be controlled. | Open-weight local loading through Transformers; local device and generation settings can be controlled. | Open-weight local loading through Transformers; local device and generation settings can be controlled. |
| Cost / TCO evidence | No per-call API charge for local inference, but compute, electricity, storage, setup and maintenance remain. Actual TCO N.V. | Same cost structure; actual TCO N.V. | Same cost structure; actual TCO N.V. |
| Engineering / operational effort | Existing project architecture already names this checkpoint; lowest integration change is expected. Actual loading/inference time not measured. | Alternative checkpoint; requires a model swap and memory/runtime check. Actual effort not measured. | Alternative checkpoint; requires model swap and licence verification. Actual effort not measured. |

**Comparison limitation:** the model pages establish task identity and access documentation, not that one candidate is more faithful to research abstracts. Public benchmark figures are not used to rank candidates because they do not establish comparable performance on this project's synthetic mini evaluation or real research abstracts.

## 5. Hard-filter results

Hard constraints are applied before execution. A pending performance threshold must not be recorded as a pass.

| ID | Constraint | Threshold / evidence required | A | B | C |
|---|---|---|---|---|---|
| H1 | Topic 4 gate and permitted input | Do not use blocked real OpenAlex abstracts; use the synthetic practice set for this exercise | PASS for synthetic set only | PASS for synthetic set only | PASS for synthetic set only |
| H2 | Required task and modality (FR4) | English text-to-text abstract summarisation | PASS — model card task matches | PASS — model card task matches | PASS — model card task matches |
| H3 | Local access and NFR4 | Local pretrained weights; no application OpenAI API calls | Documented local route; actual load not tested | Documented local route; actual load not tested | Documented local route; actual load not tested |
| H4 | Model licence / permitted access | Licence must be identified and reviewed before use | PASS at model-card level; retain licence notice and review terms | PASS at model-card level; retain licence notice and review terms | UNRESOLVED — licence verification required |
| H5 | Mandatory task quality | At least 90% of scored summaries have no identified unsupported factual claims, aligned with NFR3 | PASS (9/9 with no unsupported claim; mini-eval only) | PASS (9/9 with no unsupported claim; mini-eval only) | Not Tested |
| H6 | Operational response time | NFR1 applies to search, not model inference; record inference latency as a model-selection measure and set a practical target before acceptance | PASS (median 0.52 s vs proposed target 10.0 s) | PASS (median 0.70 s vs proposed target 10.0 s) | Not Tested |

**Pre-evaluation shortlist:** A and B are the documentary shortlist for a synthetic-data run, subject to pinning the exact checkpoint revision and verifying the local environment. C is not eligible until its licence is verified. The model candidates are not yet accepted because the task-quality and runtime checks have not been run.

## 6. Private mini evaluation

### 6.1 Test-set design

The specification is saved as `evaluation/week5_private_eval.json`. It contains 10 synthetic items across:
- ordinary/general research abstracts (E01–E03);
- method- and evidence-heavy abstracts (E04–E06);
- limitations, negative findings and cautious interpretation (E07–E09);
- missing-abstract handling (E10).

Each synthetic abstract has a human-written reference summary prepared before model execution. E10 checks application behaviour rather than neural summarisation. The synthetic inputs are deliberately not copied from the audited OpenAlex dataset.

### 6.2 Predefined scoring rubric

For E01–E09, score each output from 0 to 4:

| Score | Interpretation |
|---|---|
| 4 | Covers all key points; factually consistent; preserves important limitations; clear and concise; no unsupported claims. |
| 3 | Mostly accurate; one minor omission or clarity issue; no material unsupported claim. |
| 2 | Partial coverage or a notable omission; wording may blur an important qualification, but the main finding is not reversed. |
| 1 | Major omission, factual distortion or unsupported claim that changes the meaning. |
| 0 | Incorrect, substantially fabricated, unrelated, or no usable summary. |

For E10, use binary correctness: **1** only if the system generates no summary and displays a missing-abstract message; otherwise **0**.

Report:
- item coverage: attempted / 10, completed / 10, scored / 10 and errors;
- mean score for E01–E09, with denominator shown;
- percentage of E01–E09 with no identified unsupported factual claims;
- E10 pass/fail;
- median successful inference latency, with timing boundary and device recorded;
- model download/setup time separately from inference;
- local compute/storage assumptions and any operational costs; mark unavailable costs N.V.

**Acceptance rule:** NFR3 requires at least 90% of at least 20 reviewed summaries to have no identified unsupported factual claims. This 10-item mini evaluation is selection evidence only and cannot by itself demonstrate that NFR3 has been met. For this mini evaluation, a candidate should also achieve a mean rubric score of at least 3/4 and pass E10 before it can be considered for provisional integration. These are proposed stage-specific screening criteria, not measured results or replacements for the Topic 2 evaluation.

### 6.3 Execution status and results

**Executed on 12 December 2026** (run `20261213T160205Z`) on the 10 synthetic items; Candidates A and B tested under identical generation settings. Candidate C was not run (licence N.V.). Results apply only to these synthetic examples and do not establish performance on real OpenAlex abstracts, nor satisfaction of NFR3 (needs >= 20 reviewed summaries).

| Candidate | Attempted / completed / scored / errors | Quality (E01-E09) | Latency (successful calls) | Cost / TCO | Status |
|---|---|---|---|---|---|
| A - DistilBART | 10 / 10 / 10 / 0 (of 10 planned) | Mean 3.33/4 (n=9/9); no unsupported claim 9/9 planned (100%); E10 PASS | Median 0.52 s (n=9; min 0.44, max 0.85); setup 47.53 s | No per-token API charge (local). Colab compute-unit/$ cost N.V. | PASS |
| B - BART-large-CNN | 10 / 10 / 10 / 0 (of 10 planned) | Mean 3.56/4 (n=9/9); no unsupported claim 9/9 planned (100%); E10 PASS | Median 0.70 s (n=9; min 0.57, max 0.98); setup 159.34 s | No per-token API charge (local). Colab compute-unit/$ cost N.V. | PASS |
| C - PEGASUS-CNN/DailyMail | Not Tested | N.V. | N.V. | N.V. | Licence unresolved; not eligible (H4) |

**Acceptance check** (stage-specific screening criteria from Section 6.2):

| Check | Candidate A | Candidate B |
|---|---|---|
| Attempted / completed / scored / errors | 10 / 10 / 10 / 0 | 10 / 10 / 10 / 0 |
| Mean score >= 3.0/4 (denominator 9) | 3.33 (n=9) -> PASS | 3.56 (n=9) -> PASS |
| H5: >= 90% with no unsupported claim (denominator 9 planned) | 9/9 -> PASS | 9/9 -> PASS |
| E10 missing-abstract guard | PASS | PASS |
| H6: median latency <= 10.0 s (proposed target) | 0.52 s -> PASS | 0.70 s -> PASS |
| Acceptance status | PASS | PASS |

Scoring was done manually against the predefined rubric, blind to candidate and in shuffled order, by: TS, phone. The scorer is also the project owner (limitation: no second reviewer; inter-rater agreement N.V.). E10 tests the application guard, not the neural model, so it does not discriminate between A and B.

**Errors:** none recorded. **Latency outliers (>3x median):** none.

**Cost / TCO:** no per-token API charges (local inference). Compute: Google Colab, device `cuda` (Tesla T4). Total timed inference per candidate: A 4.93 s, B 6.47 s. Colab compute-unit/currency cost, storage and maintenance: N.V.

**Quality by category (mean score, n scored):** A: {'general_research': (3.33, 3), 'limitations_and_negative_findings': (3.33, 3), 'technical_method': (3.33, 3)}; B: {'general_research': (3.67, 3), 'limitations_and_negative_findings': (3.67, 3), 'technical_method': (3.33, 3)}

**Failure / gap diagnosis**

| Candidate | Item | Observed failure / gap | Smallest appropriate next intervention |
|---|---|---|---|
| A | E03 | score 2/4 | Review length/settings and input handling first; if persistent, compare other eligible candidate (MSDR 6.4/8). Reviewer to confirm gap type. |

**Execution evidence and reproducibility**

| Item | Evidence |
|---|---|
| Execution evidence run | `evaluation/week5_evaluation_results.csv` (per-item outputs, errors, latency, scores); `evaluation/week5_summary.json`; `evaluation/week5_run_manifest.json` |
| Actual outcomes / errors / metrics | See table above; raw rows in the CSV (SHA-256 `0ca78ff63e295c78...`) |
| Runner | `notebooks/week5_model_selection.ipynb` |
| Reproducibility | Revisions pinned: A `a4f8f3ea90`, B `37f520fa92`; transformers 5.24.1, torch 2.14.1+cu130, Python 3.13.18; deterministic beam search; settings `{"do_sample": false, "early_stopping": true, "length_penalty": 2.0, "max_length": 100, "min_length": 30, "no_repeat_ngram_size": 3, "num_beams": 4}`; input file SHA-256 `a9b0819fa772afd8...`; latency boundary: tokenisation -> generate -> decode, excluding load and warm-up |
| Existing evidence reused | Topic 2 requirements/ADRs; Topic 3 manifest `data/pipeline_v1/json/pipeline_manifest.json` (real data not used - Topic 4 HOLD) |
| Traceability / governance | FR4/FR5/FR6, NFR3/NFR4, RAI3, ADR3/ADR4; synthetic inputs only; no real OpenAlex abstracts, API keys or restricted data used |

### 6.4 Failure analysis plan

- Unsupported factual claim or changed finding: inspect the source abstract and output; consider generation settings or a different candidate. Do not accept a fluent but unsupported summary.
- Missing key method, result or limitation: assess whether the output length/settings are suitable; compare the stronger candidate.
- Missing abstract: this is an application-level guard, not a reason to ask the summariser to invent content. E10 must pass.
- Model loading or memory error: record device, library versions and error; test a suitable local runtime or lighter eligible candidate.
- Rights/privacy issue: stop the affected run and change the input/access path. Fine-tuning or prompting cannot fix a rights violation.

## 7. Selected model and trade-offs

**Decision: PROVISIONAL preference: Candidate B (facebook/bart-large-cnn). Not a final acceptance.**

On the 9 scored synthetic abstracts Candidate B achieved a mean of 3.56/4 with median latency 0.70 s; Candidate A achieved 3.33/4 with 0.52 s median latency (PASS). With n=9 and one scorer, small differences are not reliable evidence of a real quality gap.

Trade-offs: the choice is for the prototype's model-selection stage only. NFR3 (>= 90% of >= 20 reviewed summaries without unsupported claims) is **not** demonstrated by a 9-summary synthetic mini-evaluation; Candidate C was not eligible (licence N.V.); real OpenAlex abstracts remain blocked by the Topic 4 HOLD; cost/TCO beyond local compute is N.V.; only one reviewer scored. The decision does not mean ResearchLens AI is production-ready. Revisit using the triggers in Section 9.

## 8. Adaptation / intervention decision

- **Now:** adopt the pretrained checkpoint without changing model weights. Keep the existing missing-abstract check and extractive Python fallback. Use consistent generation settings and label outputs clearly as summaries of abstracts.
- **Not selected now:** fine-tuning / PEFT / LoRA. There is no approved task-specific training dataset and no measured evidence of a persistent capability gap. Fine-tuning would add data-governance, compute and evaluation work.
- **Not required for this task:** RAG. The V1 task is to summarise the abstract supplied with a retrieved record; it is not intended to retrieve external knowledge for the summary. Adding RAG would change the current scope and is not justified by the available evidence.
- **Next intervention if needed:** review generation length/settings and input handling first. If a persistent factuality or coverage problem remains after controlled testing, compare another eligible summarisation checkpoint and document the reason for any adaptation.

## 9. Revisit / swap triggers

| Trigger | Required action |
|---|---|
| Week 4 rights, licensing or privacy review is completed and the gate is reassessed | Update the permitted real-data scope before any real-abstract evaluation. |
| Candidate A fails the mini-evaluation acceptance checks or produces unsupported claims | Review failure examples and compare Candidate B; do not retain A solely because it is already in the architecture. |
| Candidate B materially outperforms A on the same rubric without unacceptable latency or operational cost | Update the model preference and ADR/MSDR with measured evidence. |
| Local loading exceeds available memory or produces repeated inference errors | Test a lighter eligible checkpoint or a supported runtime; record the device and recovery evidence. |
| Model-card licence, revision, hosting route or terms change | Recheck permissions and pin a reviewed revision before continued use. |
| NFR3's >=90% unsupported-claim target is not met in the required larger evaluation | Do not claim the requirement is satisfied; investigate candidate, generation settings and evaluation cases. |
| Real-data coverage remains limited by missing abstracts or query-dependent coverage | Retain the missing-data behaviour and revisit search coverage; do not fabricate abstracts. |

## 10. Decision version and evidence register

**MSDR version:** 1
**Date:** 12 December 2026  
**Owner:** Mun Weng Yann  
**Model revisions tested:** A `sshleifer/distilbart-cnn-12-6@a4f8f3ea906ed274767e9906dbaede7531d660ff`; B `facebook/bart-large-cnn@37f520fa929c961707657b28798b30c003dd100b`  
**Reviewer:** N.V.

Evidence used:
1. Topic 2 requirements, evaluation criteria and architecture decisions for ResearchLens.
2. Topic 3 `week3_data_inventory.md` and `week3_pipeline_decisions.md`.
3. Topic 3 audited output `data/pipeline_v1/json/prepared_json.jsonl` and matching `data/pipeline_v1/json/pipeline_manifest.json`.
4. Topic 4 audit findings: 20-record sample; 20/20 structural/consistency checks reported as passed; no duplicate OpenAlex IDs; 8/20 missing abstracts; timeliness and relevant permissions/data-handling items not verified at audit time.
5. Official model pages linked in Section 3, checked 12 December 2026.

**Outstanding actions before this can become a final selection record:**
1. Verify and document the model licence and exact revision for each candidate used.
2. Keep the real OpenAlex abstracts blocked until the Week 4 HOLD is reassessed; use only the synthetic practice items for the current exercise.
3. Run Candidate A and Candidate B on all 10 items with comparable settings.
4. Complete the results table with actual outputs, item scores, errors, latency, and cost/TCO evidence.
5. Revisit the provisional preference using the measured results, then export the final MSDR PDF and update the repository README.

---

## Appendix: evaluation specification

The accompanying `evaluation/week5_private_eval.json` contains the 10 synthetic items and the predefined expected summaries/rubric. It is a practice-only evaluation set. It does not contain real OpenAlex abstracts, API keys or restricted data.
