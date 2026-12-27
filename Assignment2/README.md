# DLC — Assignment 2: Operation Night Shift

**Team:** Mimesis  
**Course:** Deep Learning in Cybersecurity (DLC), Astana IT University

## Project overview

This project implements and evaluates two offline security detectors: a character-level CNN for phishing URLs and a gated recurrent unit (GRU) for anomalous HDFS log sequences. Both deep models are compared against logistic regression baselines, with preprocessing fitted on training data and model thresholds selected on validation data. The handover script loads the saved models and scores CSV files without opening URLs, accessing the network, or retraining.

## Repository structure

```text
Assignment2/
├── README.md
├── requirements.txt
├── predict.py
├── redteam_urls.csv
├── notebooks/
│   ├── part1_phishing.ipynb
│   ├── part2_logs.ipynb
│   └── part3_handover.ipynb
├── models/
│   ├── cnn_checkpoint.pt
│   ├── cnn_threshold.txt
│   ├── tfidf_baseline.joblib
│   ├── log_gru.pt
│   ├── log_config.json
│   └── log_count_lr.joblib
├── results/
│   ├── part1_test_metrics.csv
│   ├── part1_split_manifest.csv
│   ├── redteam_scored.csv
│   ├── log_sample_stats.json
│   ├── log_split_stats.csv
│   ├── log_seen_unseen.csv
│   ├── log_split_manifest.csv
│   ├── log_gru_history.csv
│   ├── log_gru_learning_curves.png
│   ├── log_validation_thresholds.csv
│   ├── log_test_metrics.csv
│   ├── log_order_test.csv
│   ├── log_explained_blocks.csv
│   ├── log_explained_events.csv
│   ├── redteam_predictions.csv
│   ├── log_test20_predictions.csv
│   └── handover_forecast.csv
└── report/
    └── DLC_A2_Mimesis_report.pdf
```

- `notebooks/`: executed notebooks with outputs and interpretation.
- `models/`: final neural checkpoints, fitted baselines, vocabularies/configuration and validation-selected thresholds. The CNN vocabulary is included in its checkpoint; the GRU vocabulary is saved in its JSON configuration.
- `results/`: evaluation metrics, manifests, figures and prediction outputs.
- `report/`: final report with evidence and contribution/disclosure appendices.
- `datasets/` and `local_analysis/`: local-only folders for source data and temporary inputs. They are not committed to GitHub.

## Datasets

Download datasets separately. Only the specified columns are needed.

- **PhiUSIIL Phishing URL Dataset**, UCI Machine Learning Repository, dataset ID 967: [dataset page](https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset). Use URL, Domain and label; invert the original label so 1 = phishing and 0 = legitimate.
- **Loghub HDFS_v1**, [official Loghub archive](https://zenodo.org/records/8196385). Extract the preprocessed Event_traces.csv, anomaly_label.csv and HDFS.log_templates.csv (or the numeric-ID HDFS_templates.csv if that is the matching release). Label 1 = anomaly; 0 = normal.

Example local layout:

```text
datasets/
├── PhiUSIIL_Phishing_URL_Dataset.csv
└── HDFS_v1/
    └── preprocessed/
        ├── Event_traces.csv
        ├── anomaly_label.csv
        └── HDFS.log_templates.csv
```

## Environment

Python 3.12, PyTorch, NumPy, pandas, scikit-learn, matplotlib, joblib and Jupyter Notebook. The GRU was executed on an NVIDIA GeForce RTX 3050 using Python 3.12.16 and PyTorch 2.14.1+cu126; Part 1 used PyTorch 2.16.0+cpu. See requirements.txt for the pinned versions exported from the working environment. A compatible CPU-only PyTorch installation is sufficient for prediction; CUDA is optional for training. The PyTorch wheel must match the platform and selected CPU/CUDA build. Different hardware/software may produce small differences in training outcomes.

On the original Windows setup, using Anaconda Prompt:

```cmd
conda activate dl-cyber
cd /d D:\DeepLearning\Assignment2
jupyter notebook
```

For a fresh environment, create a Python 3.12 Conda environment and install the pinned packages from requirements.txt, using the appropriate PyTorch wheel source for the pinned build. The existing environment is recommended for exact reproduction.

## Reproduction order

1. **Part 1:** Open the phishing notebook and update the dataset path in the loading cell to your local PhiUSIIL CSV. Run the notebook from top to bottom. It uses seed 42, a domain-grouped 70/15/15 split, character TF-IDF with logistic regression and a character CNN. Copy the saved CNN checkpoint and threshold and the exported TF-IDF baseline to models/. Save part1_test_metrics.csv, the split manifest and scored red-team output in results/, and redteam_urls.csv in the project root. Use the same split and vocabulary when reproducing metrics.
2. **Part 2:** Open the log notebook. Update ROOT and DATASET_ROOT in the setup cell to the local project and HDFS directories. Run the notebook in order. It joins block labels and event traces, stratifies a 150,000-block sample with seed 42, trains a count-based logistic regression and a packed GRU, and evaluates seen/unseen sequences and the event-order experiment. The notebook saves models, metrics and local_analysis/log_test20_input.csv automatically.
3. **Part 3:** Open the handover notebook; set ROOT to the project directory. Run all cells using the already trained models and exported validation thresholds. Both prediction CSV files and the forecast table are saved in results/. No training or threshold selection occurs in this step.

Run the notebooks sequentially if reproducing from scratch. The notebooks supplied with the submission retain their executed outputs.

## Prediction tool

Inputs contain exactly one of the columns `url` or `events`. Other columns are preserved. The tool adds `score` (sigmoid output) and `alert` (0 or 1 at the stored validation threshold).

Run from the project directory using the trained models:

```cmd
python predict.py redteam_urls.csv results/redteam_predictions.csv
python predict.py local_analysis/log_test20_input.csv results/log_test20_predictions.csv
```

Part 2 generates the 20-block local input. To repeat just the inference demonstration without the source datasets, reconstruct that input from the committed scored output:

```cmd
python -c "from pathlib import Path; import pandas as pd; Path('local_analysis').mkdir(exist_ok=True); pd.read_csv('results/log_test20_predictions.csv', dtype=str, keep_default_na=False).drop(columns=['score','alert']).to_csv('local_analysis/log_test20_input.csv',index=False)"
```

Never open or resolve URLs from the input. Scores are model outputs, not calibrated probabilities.

## Test results

PR-AUC is reported as average precision (AP). FPR is the false-positive rate among actual negative examples.

| Model | Test population | PR-AUC (AP) | F1 | FPR |
|---|---|---:|---:|---:|
| TF-IDF logistic regression | Unseen URL domains | 0.999458 | 0.998007 | 0.0348% |
| Character CNN | Unseen URL domains | 0.999388 | 0.998277 | 0.0149% |
| Event-count logistic regression | All HDFS test blocks | 0.956159 | 0.977020 | 0.1419% |
| GRU | All HDFS test blocks | 0.987433 | 0.979405 | 0.0458% |
| Event-count logistic regression | Unseen HDFS sequences | 0.865829 | 0.941748 | 3.6585% |
| GRU | Unseen HDFS sequences | 0.967158 | 0.937173 | 1.3720% |

The CNN threshold is 0.4 and the GRU threshold is approximately 0.646281. The GRU detected 642 of 659 anomalies, generated 10 false alerts and missed 17 anomalies on all test blocks. Shuffling the order of retained events while preserving their counts reduced GRU AP from 0.987433 to 0.128956.

## Limitations

The high phishing metrics are affected by dataset-specific URL formatting. The original red-team evasion examples reused legitimate training URLs, so their scores demonstrate inference but do not establish successful phishing evasion or attack resistance. The log test includes 96.22% exact sequences also observed in training; unseen sequences are therefore reported separately. Truncation to 28 events can hide late anomaly indicators. The reported test metrics and forecasts are conditional on the test distributions and are not guaranteed on real traffic.

## Contributions and reproducibility

Part 1: URL preprocessing, TF-IDF baseline, CNN and red-team evaluation. Part 2: HDFS preparation, count baseline, GRU, order test and event-level analysis. Part 3: standalone inference tool, handover notebook and forecasts. Report: integration, evidence and contribution statement. See Appendix B of the final report for each member's actual contributions, commit references and disclosure of any instructor-permitted AI assistance.

The source datasets, instructor case pack, Python environments and caches must not be included in the submission. Final model artifacts must collectively stay below 50 MB.
