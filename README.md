# Cross-Dataset Generalization

![tests](https://github.com/EsraaAsker/cross-dataset-generalization/actions/workflows/tests.yml/badge.svg)

Do wearable exercise-quality models trained on one dataset survive on another? This repository holds the experiments, the manifests and the derived metrics for that question across three datasets.

## Datasets

| Dataset | Role | Notes |
|---|---|---|
| KneE-PAD | primary | 1989 trial records, knee-pad IMUs, squat and knee-extension exercises with Correct and Error states. |
| PHYTHMO | second cohort | 338 records, squat and knee-flexion exercises, used subject-held-out to test transfer. |
| GAITEX | audit only | Zenodo record 15729056 (v1.0.0, CC BY 4.0), a 17.7 GB archive with nine IMUs, 19 participants and movement-quality annotations. Audited from metadata and archive structure, not trained on. |

Common preprocessing: 100 Hz, 200-sample windows, 25-sample stride, one label mapping per dataset recorded in `src/cross_dataset_manifest.json`.

## Experiments

E1 KneE-PAD only, E2 PHYTHMO with subjects held out, E3 both datasets in the training pool, E4 the same pool with class balancing.

Tree ensembles on hand-crafted features (`cross_dataset_extratrees_summary.csv`, mean ± SD over folds):

| Experiment | Accuracy | Balanced accuracy | Macro-F1 | Error recall |
|---|---|---|---|---|
| E1 KneE-PAD only | 0.921 ± 0.020 | 0.924 ± 0.019 | 0.923 ± 0.019 | 0.843 |
| E2 PHYTHMO subject held out | 0.805 ± 0.092 | 0.810 ± 0.096 | 0.797 ± 0.107 | 0.943 |
| E3 combined training | 0.894 ± 0.023 | 0.887 ± 0.028 | 0.893 ± 0.025 | 0.841 |
| E4 balanced combined training | 0.899 ± 0.020 | 0.894 ± 0.023 | 0.899 ± 0.021 | 0.837 |

Small deep baselines, same splits (`cross_dataset_dl_summary.csv`, 3 epochs, 1D-CNN, CNN-BiLSTM and a small temporal transformer):

| Experiment | Best architecture | Accuracy | Balanced accuracy |
|---|---|---|---|
| E1 KneE-PAD only | Small temporal transformer | 0.666 ± 0.031 | 0.651 ± 0.036 |
| E2 PHYTHMO subject held out | 1D-CNN | 0.236 ± 0.173 | 0.305 ± 0.123 |
| E3 combined, tested on KneE-PAD | all three | 0.266 | 0.250 |

The honest reading: the tree ensemble on explicit features generalizes far better than the short deep baselines at this budget, and the subject-held-out case is where accuracy collapses. Pooling the two datasets does not beat training on KneE-PAD alone, and the deep runs are a 3-epoch baseline, not a tuned result. Cross-dataset transfer from KneE-PAD to PHYTHMO is reported separately in `all_pairs_fold_metrics.csv` and `cross_dataset_extratrees_paired_wilcoxon.csv`.

## Files

```
src/cross_dataset_phytmo_extratrees.py    E1 to E4 for the tree ensemble
src/cross_dataset_phytmo_dl.py            the deep baselines
src/analyze_aug.py                        augmentation comparison
src/all_pairs_*.csv, src/cross_dataset_*_summary.csv, *_fold_metrics.csv   derived results
src/gaitex_*.py, src/gaitex_audit_notes.md                                 the GAITEX audit
src/features_extraction.m                 the MATLAB feature extractor used for the window features
src/download_phytmo_parallel.sh           parallel fetch of the PHYTHMO archives
```

## Run

```bash
pip install -r requirements.txt
python src/cross_dataset_phytmo_extratrees.py
```

Set `KNEEPAD_ROOT` (and the PHYTHMO path inside the script) to your local copies, or edit the paths at the top. Raw recordings are not redistributed here; the manifests and derived metrics are.
