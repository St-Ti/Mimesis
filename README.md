# Mimesis
deep learning course AITU

# DLC — Assignment 1

## Project description

Leakage-Free Data Preparation and MLP-Based Intrusion Detection
using the CIC-IDS2017 dataset.

## Team contributions

- Aligozhin Maxim: Tasks 1 and 2 — data preparation.
- Vladimir Begalinov: Tasks 3 and 4 — classical baselines and MLP.
- Suleimenova Malika : Tasks 5 and 6 — evaluation and leakage experiment.

## Dataset

Download the official CIC-IDS2017 MachineLearningCSV archive.
Verify the archive checksum and extract the eight CSV files.

The raw dataset and processed feature arrays are excluded from Git.

The preprocessing notebook generates:
- processed/processed_splits.npz
- processed/split_manifest.json
- processed/labels_train.csv
- processed/labels_val.csv
- processed/labels_test.csv

## Execution order

1. notebooks/Task1_2.ipynb
2. notebooks/Task3_4_Begalinov_Vladimir.ipynb
3. notebooks/Task5_6.ipynb

Adjust the data paths if necessary.

## Tasks 3 and 4 — Environment

- Python: 3.12.16
- PyTorch: 2.14.1+cu126
- CUDA runtime: 12.6
- NumPy: 2.5.5
- pandas: 3.1.2
- scikit-learn: 1.10.0

Additional dependency versions are listed in requirements-task34.txt.

## Hardware

- CPU: Intel Core i5-8600K
- RAM: 32 GB
- GPU: NVIDIA GeForce RTX 3050
- GPU memory: 8 GB
- Operating system: Windows 10

Classical models are trained on the CPU.
The MLP is trained using CUDA acceleration.

## Reproducibility

- Data split seed: 42
- Baseline seed: 42
- MLP seeds: 42, 123, 2026
- Model-selection metric: validation Average Precision (AP)
- MLP early stopping patience: 5
- Selected MLP checkpoint: seed 123, epoch 14

## Expected runtime — Tasks 3 and 4

- Baseline hyperparameter search: approximately 24 seconds
  of candidate model fitting, excluding evaluation overhead.
- Final baseline training: approximately 87 seconds.
- Three MLP training runs: approximately 19.4 minutes.

Total runtime is approximately 21–25 minutes on the
specified hardware, excluding preprocessing.

## Outputs

- results/: Experiment tables and learning curves.
- models/: Locally generated trained models and configuration.

The test set is reserved for Task 5.

## References and disclosure

List the dataset source, relevant publications, reused code,
and any instructor-approved AI assistance here.
