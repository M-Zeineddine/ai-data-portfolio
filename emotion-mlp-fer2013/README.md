# Facial Emotion Classification on FER2013 (MLP-1 vs MLP-2)

The goal is to classify 48×48 grayscale faces from FER2013 into 7 emotions (angry, disgust, fear, happy, sad, surprise, neutral) and to compare an MLP with 1 hidden layer (MLP-1) and an MLP with 2 hidden layers (MLP-2) in accuracy, macro F1, number of parameters and training time.

## Dataset
- FER2013 from Kaggle (`msambare/fer2013`), downloaded with `kagglehub`
- 28,709 training images and 7,178 test images, 48×48 grayscale (2,304 pixels)
- Very imbalanced: happy is 25% of the training set and disgust only 1.5% (436 images), so we report macro F1 and not only accuracy

## Pipeline
1. **EDA**: dataset size, images per class, sample images
2. **Preprocessing**: stratified train / validation split (85% / 15% of the Kaggle train set, the Kaggle test set is only used at the end), flatten to 2,304 values and scale pixels to 0-1
3. **PCA**: fitted on the training set only, we test N_PCA = 50, 100, 150, 200
4. **MLP-1** (N_PCA → 128 → 7) and **MLP-2** (N_PCA → 256 → 128 → 7) in PyTorch, cross-entropy loss, Adam, dropout, optional weight decay, 20 epochs, batch size 64, seed 42
5. **Comparison**: parameters (by hand and with PyTorch), training time, validation accuracy and macro F1, small hyperparameter tuning (learning rate, weight decay, dropout)
6. **Test evaluation** of the best MLP-1 and MLP-2: classification report, confusion matrix, loss curves, correct / wrong examples
7. **MLflow**: all runs logged (params, metrics, loss per epoch, loss curves, confusion matrix and report for the best models)
8. **Airflow**: DAG `dags/fer2013_pipeline.py`: download_data → check_data → preprocess_pca → train_mlps → evaluate_mlps

## Project structure
```
FER2013_MLP_Project/
|-- notebooks/FER2013_MLP.ipynb   # full notebook with analysis
|-- src/
|   |-- preprocessing.py          # loading, split, normalization, PCA
|   |-- models.py                 # MLP-1 and MLP-2
|   |-- train.py                  # training loop, one experiment
|   |-- evaluate.py               # metrics and plots
|-- dags/fer2013_pipeline.py      # Airflow DAG
|-- screenshots/                  # MLflow UI screenshots
|-- Dockerfile, docker-compose.yml  # run the DAG with Airflow in Docker
|-- requirements.txt
|-- README.md
```

## How to run
**Notebook**
```
python -m venv .venv
.venv\Scripts\activate        (Windows)   or   source .venv/bin/activate
pip install -r requirements.txt
```
Then open `notebooks/FER2013_MLP.ipynb` and Run All. The first run downloads the data and saves it to `fer2013.npz` (reading the images takes a few minutes, after that it loads in about a second).

**MLflow**: in the notebook folder run `mlflow ui` and open http://127.0.0.1:5000 (experiment `fer2013_mlp`).

**Airflow**: Airflow doesn't run natively on Windows, so use Linux / WSL or Docker.
- Without Airflow, the same pipeline can be run with `python dags/fer2013_pipeline.py`
- With Airflow (local): `pip install apache-airflow`, copy or link `dags/fer2013_pipeline.py` into your Airflow `dags/` folder (keep the `src/` folder next to `dags/`), run `airflow standalone` and trigger `fer2013_mlp_pipeline` from the UI
- With Docker (Dockerfile + docker-compose.yml in this folder):
  - (optional) put `fer2013.npz` in a `data/` folder next to the Dockerfile to skip the download
  - `docker compose up --build`, then open http://localhost:8080 (login admin / admin) and trigger `fer2013_mlp_pipeline`
  - or run the whole DAG once from the terminal: `docker compose run --rm airflow dags test fer2013_mlp_pipeline`
  - results go to `data/` (best models, confusion matrices, reports) and `mlruns/mlflow.db` (open it with `mlflow ui --backend-store-uri sqlite:///mlruns/mlflow.db`)

The tasks share data through files in `data/` (or the folder in `FER_WORK_DIR`), and they log to MLflow (`mlflow.db` in the project folder, or `MLFLOW_TRACKING_URI`).

## Key results (validation set, 20 epochs, lr 0.001)
| Model | N_PCA | Hidden sizes | # Params | Training time (s) | Val Acc | Macro F1 |
|---|---|---|---|---|---|---|
| MLP-1 | 150 | 128 | 20,231 | 10.2 | 0.422 | 0.361 |
| MLP-2 | 150 | 256, 128 | 72,455 | 15.7 | 0.451 | 0.428 |
| MLP-1 (best) | 200 | 128 | 26,631 | 10.8 | 0.437 | 0.383 |

Test set (used once at the end):
- MLP-2, PCA 150: accuracy 0.462, macro F1 0.447
- MLP-1, PCA 200: accuracy 0.443, macro F1 0.401

In our experiments MLP-2 was better than MLP-1 for every PCA size, mostly in macro F1, but with about 3 times more parameters and about 1.5 times more training time. Both models start overfitting after about 10 epochs. Happy and surprise are the easiest emotions, fear, angry and sad the hardest, and disgust is rarely predicted because of the imbalance.

Note: the training times change from run to run and the scores can change a little between computers (different PyTorch builds), even with the same seed.
