# Mimesis

# DLC — Assignment 1

Astana IT University — CS-2427

## Team Members

- Maxim Aligozhin
- Vladimir Begalinov
- Malika Suleimenova


## Project Description

This project investigates leakage-free data preparation and
machine learning-based intrusion detection using the
CIC-IDS2017 dataset.

Logistic Regression, Histogram Gradient Boosting and a
PyTorch Multilayer Perceptron (MLP) are compared using
independent training, validation and test splits.

An additional controlled experiment demonstrates the
effects of data leakage caused by duplicate flows and
preprocessing fitted on the complete dataset.

## Team contributions

- Aligozhin Maxim: Tasks 1 and 2 — data preparation.
- Vladimir Begalinov: Tasks 3 and 4 — classical baselines and MLP.
- Suleimenova Malika : Tasks 5 and 6 — evaluation and leakage experiment.

## Repository Structure

| Directory / File | Description |
|---|---|
| `notebooks/` | Executed Jupyter notebooks covering Tasks 1–6, including code, outputs and interpretation. |
| `models/` | Trained classical models, MLP checkpoints and model configurations. |
| `processed/` | Split manifest and locally generated preprocessed data. Dataset files are excluded from Git. |
| `results/` | Experimental metrics, hyperparameter search results, training histories, learning curves and evaluation figures. |
| `requirements` | Dependencies for dataset preparation, if retained separately. |
| `requirements-task34.txt` | Dependencies for model training and evaluation. |
| `.gitignore` | Excludes datasets, temporary files, private analysis records and unnecessary files from version control. |
| `README.md` | Project documentation and reproducibility instructions. |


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

## Execution Order

1. Download and extract the original CIC-IDS2017
MachineLearningCSV dataset.
2. Configure the dataset and project paths in the notebooks.
3. Install the required Python dependencies.
4. Run the Task 1–2 notebook to audit and preprocess the data.
5. Run the Task 3–4 notebook to train the classical baselines
and PyTorch MLP.
6. Run Task5_Evaluation.ipynb to evaluate the saved models.
7. Run Task6_Leakage_Experiment.ipynb to reproduce the
deliberately leaky pipeline experiment.

The generated processed dataset files must be stored
locally in the processed/ directory.

The original and processed datasets are not included
in this repository.

## Tasks 3 and 4 — Environment

- Python: 3.12.16
- PyTorch: 2.14.1+cu126
- CUDA runtime: 12.6
- NumPy: 2.5.5
- pandas: 3.1.2
- scikit-learn: 1.10.0

Additional dependency versions are listed in requirements-task34.txt.

## Experimental Configuration

- Dataset: CIC-IDS2017 MachineLearningCSV
- Cleaned features: 71
- Training split: 1,748,673 flows
- Validation split: 374,392 flows
- Test split: 374,326 flows
- Dataset splitting seed: 42
- MLP seeds: 42, 123, 2026
- Classification task: Binary intrusion detection
- Primary evaluation metric: PR-AUC (Average Precision)
- Threshold selection: Maximum validation F1-score

### Hardware

For task 3 and 4:
- CPU: Intel Core i5-8600K
- RAM: 32 GB
- GPU: NVIDIA GeForce RTX 3050
- GPU memory: 8 GB
- Operating system: Windows 10

Classical models are trained on the CPU.
The MLP is trained using CUDA acceleration.

### Software

- Python: 3.12.16
- PyTorch: 2.14.1+cu126
- Scikit-learn: 1.10.0
- NumPy: 2.5.5
- pandas: 3.1.2

### Conda Environment

Open Anaconda Prompt and create a dedicated environment:

```bash
conda create -n dl-cyber python=3.12 -y
conda activate dl-cyber
```

Install the dependencies from the repository:

```bash
python -m pip install -r requirements-task34.txt
```

If Jupyter Notebook is not included in the requirements:

```bash
python -m pip install notebook ipykernel
```

Install a PyTorch build compatible with the available hardware.
The official PyTorch installation selector provides the 
appropriate CPU or CUDA installation command:

https://pytorch.org/get-started/locally/

Register the environment as a Jupyter kernel:

```bash
python -m ipykernel install --user --name dl-cyber --display-name "Python (DL Cyber)"
```

Launch Jupyter Notebook from the project directory:

```bash
jupyter notebook
```

Select the Python (DL Cyber) kernel when opening the notebooks.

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

## Final Test Results

| Model | PR-AUC | F1-score | FPR |
|---|---:|---:|---:|
| Logistic Regression | 0.988263 | 0.960850 | 0.011692 |
| Gradient Boosting | 0.999198 | 0.998241 | 0.000332 |
| MLP | 0.999731 | 0.995721 | 0.000486 |

The MLP achieved the highest PR-AUC, while Gradient
Boosting achieved the highest F1-score and the lowest
false positive rate.

### MLP Configuration

| Parameter | Value |
|---|---|
| Architecture | 71 → 128 → 64 → 1 |
| Hidden activation | ReLU |
| Dropout | 0.2 |
| Trainable parameters | 17,537 |
| Optimizer | Adam |
| Learning rate | 0.001 |
| Weight decay | 0.0001 |
| Batch size | 2,048 |
| Maximum epochs | 30 |
| Early stopping patience | 5 |
| Positive class weight | 4.8759 |
| Selected seed | 123 |

## Leakage Experiment

The naive pipeline retained duplicate flows and fitted
preprocessing on the complete dataset before splitting.

A total of 58,676 naive test flows (13.82%) had an exact
feature-vector copy in the training set.

Gradient Boosting PR-AUC increased from 0.999198 to
0.999743 under the naive evaluation protocol.

The naive results are not considered valid estimates of
generalization performance.

## References

1. Sharafaldin et al. (2018). Toward Generating a New 
   Intrusion Detection Dataset and Intrusion Traffic 
   Characterization.

2. Engelen et al. (2021). Troubleshooting an Intrusion 
   Detection Dataset: The CICIDS2017 Case Study.

3. Arp et al. (2022). Dos and Don'ts of Machine Learning 
   in Computer Security.

4. Saito and Rehmsmeier (2015). The Precision-Recall Plot 
   Is More Informative than the ROC Plot When Evaluating 
   Binary Classifiers on Imbalanced Datasets.
