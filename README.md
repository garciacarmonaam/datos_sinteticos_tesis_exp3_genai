# Synthetic Spanish ICU narratives — doctoral experiment III

Research code accompanying the manuscript *Evaluating Synthetic Spanish Clinical Narratives: Limitations Revealed by Clinicians and LLM-as-Judge* (manuscript under preparation). The experiment examines whether synthetic Spanish clinical narratives can complement real reports for information extraction research. It also examines origin judgments made by two clinicians and two medical language models.

The repository preserves the eight Python source files from the archived experiment. The scripts and prompts remain in Spanish because they form part of the experimental conditions. Reviewed aggregate results are supplied separately; no patient reports or generated narratives are distributed here.

## Repository contents

| File | Purpose |
| --- | --- |
| `main.py` | Generation pipeline; incremental JSON/PDF export and optional validation-set preparation |
| `config.py` | Field lists, prompt template, paths and generation settings |
| `cargador_pdfs.py` | Loads seed reports and extracts PDF text |
| `variabilidad.py` | Samples clinical and demographic fields and dates |
| `ollama_generator.py` | Calls the local Ollama generation endpoint |
| `exportador_pdfs.py` | Exports generated narratives to PDF |
| `clinical_evaluator_plausibility.py` | Original four-prompt automated evaluator |
| `run_evaluation.py` | Runs automated evaluation for one configured judge |
| `results/` | Aggregate corpus descriptors and classification counts derived from the archived outputs and clinician spreadsheets |
| `reproduce_metrics.py` | Recalculates reported classification metrics from the reviewed aggregate files |
| `parse_labels_strict.py` | Proposed exact-label parser for future experiments; not used in the published-result calculations |

## Setup

Install Python 3 and Ollama. Run the following commands from the repository root in an isolated Python environment:

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
ollama pull qwen3
```

Ensure the Ollama service is running locally at `http://127.0.0.1:11434`. Dependency versions and model digests were not captured in the original archive; the requirements file lists direct dependencies without claiming an exact historical environment. Record the Python and Ollama versions and installed model tags/digests before a new run.

## Generate narratives

1. Place authorized, anonymized seed PDFs in the local `semillas/` directory. The original experiment used six reports named `Hist1.pdf` to `Hist6.pdf`. These files are not included.
2. **Check `MODELO_OLLAMA` in `config.py`.** The thesis describes Qwen3, while the archived config defaults to `llama3.2:latest`. This discrepancy cannot be resolved from the stored generation metadata. To run a new Qwen3 experiment, set `MODELO_OLLAMA` to the exact installed Qwen3 tag. Record this change and its digest. For a small smoke test, reduce `N_SINTETICOS` before running.
3. Run `python main.py`. Generated PDFs and JSON metadata are saved under `salida/`. Use a clean output directory for a new run; existing outputs affect the pipeline's resume logic.

Each iteration selects a seed report and samples seven requested fields. The prompt asks the model to follow the seed's style without using personal names. The default temperature range is 0.5–1.25, with `num_predict=800`, `top_p=0.95`, `top_k=40` and `repeat_penalty=1.1`. The acceptance threshold is a nonempty response longer than 100 characters. These settings and requested fields are not evidence of clinical correctness or privacy preservation. Sampling of diagnoses and reasons for admission is independent; implausible combinations can occur.

The optional validation-set helper in `main.py` is not a complete reconstruction of the three human evaluation batches used in the manuscript. The original clinician evaluation used separate spreadsheets and partially overlapping document sets.

## Automated evaluation

After generation, obtain the appropriate medical model tags in Ollama. Edit `MODEL_NAME` in `run_evaluation.py` to select the installed model (the archived runs record `medgemma` and `meditron`). Run:

```bash
python run_evaluation.py
```

The script reads `salida/dataset_metadatos_final.json`, draws 200 records using seed 42, and runs four prompt variants at temperature zero. It sends only the first 1,500 characters of each text. Repeat for the other model. Record the selected identifiers and full model replies in future runs, subject to privacy constraints.

### Known limitation of the historical evaluator

The neutral prompt requests `MEDICO` or `NO_MEDICO`. The original parser tests for `MEDICO` first, so `NO_MEDICO` can be normalized to `HUMANO`. The other prompts also use substring matching. The archived results contain normalized labels rather than the original responses; the extent of the error cannot be reconstructed. The aggregate results here are the recorded historical outputs, not corrected model predictions. `parse_labels_strict.py` supplies a proposed exact-label alternative for a new, separately documented run. It is intentionally not wired into the archived evaluator.

The original evaluator reports conditional HUMAN and AI proportions among valid outputs. The manuscript uses all attempted records as the denominator, retaining failures as NC. The two definitions differ when invalid outputs occur.

## Reproduce the reported aggregate metrics

```bash
python reproduce_metrics.py
python -m unittest test_parse_labels_strict.py
```

The first command requires only Python's standard library. It calculates sensitivity, specificity, accuracy, uncertainty and observed agreement from `results/human_counts.csv`, and classification proportions from `results/judge_counts.csv`. The human assessment includes 60 presentations (40 distinct reports) per clinician. The automated set contains 200 synthetic narratives. All 20 synthetic-only records evaluated by clinicians also occurred in the automated set, verified against the archived identifiers. The shared-subset counts are provided without exposing identifiers.

The aggregate tables support recalculation of the reported descriptive statistics but not independent validation of clinical annotations or a full regeneration of the corpus. The historical evaluator's interpretive labels such as “EXCELENTE” are not clinical validation findings.

## Data governance and scope

Do not commit seed PDFs, generated clinical text, patient-level metadata, evaluation workbooks, raw replies or notebook outputs. Synthetic text can reproduce sensitive details from its inputs. This repository is research software, not a medical device or a clinical decision-support system. The generated narratives should not be used for patient care or assumed to substitute for real clinical records. No license for redistribution of clinical documents is granted. A software license may be added by the rights holders after approval.

## Related research

- Garcia-Carmona et al. (2025), *Leveraging Large Language Models for Accurate Retrieval of Patient Information From Medical Reports: Systematic Evaluation Study*, JMIR AI. https://doi.org/10.2196/68776
- Xu et al. (2024), *Knowledge-Infused Prompting: Assessing and Advancing Clinical Text Data Generation with Large Language Models*, Findings of ACL. https://doi.org/10.18653/v1/2024.findings-acl.916
- Kumichev et al. (2024), *MedSyn: LLM-Based Synthetic Medical Text Generation Framework*. https://doi.org/10.1007/978-3-031-70381-2_14
- Alshaikhdeeb et al. (2026), *Generation of synthetic clinical text: a systematic review*, npj Digital Medicine. https://doi.org/10.1038/s41746-026-03438-z

For citation of this experiment, use the manuscript title above until the final bibliographic details and DOI are available.
