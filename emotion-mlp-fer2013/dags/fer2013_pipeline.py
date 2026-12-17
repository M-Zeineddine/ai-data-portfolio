import os
import sys
import json
from datetime import datetime

import numpy as np

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_DIR, 'src'))
WORK_DIR = os.environ.get('FER_WORK_DIR', os.path.join(PROJECT_DIR, 'data'))
MLFLOW_URI = os.environ.get('MLFLOW_TRACKING_URI', 'sqlite:///' + os.path.join(PROJECT_DIR, 'mlflow.db'))

PCA_SIZES = [50, 100, 150, 200]
MODELS = ['MLP-1', 'MLP-2']


def _path(name):
    os.makedirs(WORK_DIR, exist_ok=True)
    return os.path.join(WORK_DIR, name)


def download():
    # if fer2013.npz is already in WORK_DIR we don't need the jpgs
    if os.path.exists(_path('fer2013.npz')):
        with open(_path('data_dir.txt'), 'w') as f:
            f.write('')
        print('fer2013.npz found in', WORK_DIR, '-> skipping the download')
        return
    from preprocessing import download_data
    data_dir = download_data()
    with open(_path('data_dir.txt'), 'w') as f:
        f.write(data_dir)
    print('Data downloaded to', data_dir)


def check():
    from preprocessing import load_dataset, check_data
    with open(_path('data_dir.txt')) as f:
        data_dir = f.read().strip()
    X_train_full, y_train_full, X_test, y_test = load_dataset(data_dir, cache_file=_path('fer2013.npz'))
    counts = check_data(X_train_full, y_train_full, X_test, y_test)
    print('Train images:', len(X_train_full), ' Test images:', len(X_test))
    print('Images per class:', counts)


def preprocess():
    from preprocessing import split_and_normalize, fit_pca
    data = np.load(_path('fer2013.npz'))
    X_train, X_val, y_train, y_val, X_test = split_and_normalize(
        data['X_train_full'], data['y_train_full'], data['X_test'])
    pca, Z_train, Z_val, Z_test = fit_pca(X_train, X_val, X_test, n_components=max(PCA_SIZES))
    np.savez_compressed(_path('pca_features.npz'), Z_train=Z_train, Z_val=Z_val, Z_test=Z_test,
                        y_train=y_train, y_val=y_val, y_test=data['y_test'],
                        explained=pca.explained_variance_ratio_)
    print('PCA features saved:', Z_train.shape, Z_val.shape, Z_test.shape)


def train():
    import mlflow
    import torch
    from train import run_experiment
    from evaluate import save_loss_curves

    d = np.load(_path('pca_features.npz'))
    mlflow.set_tracking_uri(MLFLOW_URI)
    mlflow.set_experiment('fer2013_mlp_airflow')

    best = {}
    for n in PCA_SIZES:
        for m in MODELS:
            r = run_experiment(d['Z_train'], d['y_train'], d['Z_val'], d['y_val'], m, n)
            with mlflow.start_run(run_name=f"{m}_pca{n}") as run:
                mlflow.log_params({'model_type': m, 'pca_components': n, 'lr': r['lr'],
                                   'weight_decay': r['weight_decay'], 'dropout': r['dropout'],
                                   'epochs': r['epochs'],
                                   'hidden_sizes': '128' if m == 'MLP-1' else '256,128'})
                mlflow.log_metrics({'val_accuracy': r['val_acc'], 'val_macro_f1': r['val_f1'],
                                    'num_params': r['params'], 'training_time': r['time']})
                for epoch, (tl, vl) in enumerate(zip(r['train_losses'], r['val_losses'])):
                    mlflow.log_metrics({'train_loss': tl, 'val_loss': vl}, step=epoch + 1)
                curve = _path(f'loss_{m}_pca{n}.png')
                save_loss_curves(r['train_losses'], r['val_losses'], curve, f'{m}, PCA {n}')
                mlflow.log_artifact(curve)
                run_id = run.info.run_id
            print(f"{m} PCA {n}: val acc {r['val_acc']:.3f}  macro F1 {r['val_f1']:.3f}")
            # the best model of each type = highest validation macro F1
            if m not in best or r['val_f1'] > best[m]['val_f1']:
                best[m] = {'n_pca': n, 'val_f1': r['val_f1'], 'run_id': run_id}
                torch.save(r['model'].state_dict(), _path(f'best_{m}.pt'))

    with open(_path('best_models.json'), 'w') as f:
        json.dump(best, f, indent=2)
    print('Best models:', best)


def evaluate_models():
    import mlflow
    import torch
    from models import MLP1, MLP2
    from preprocessing import CLASSES
    from evaluate import predict, report, save_confusion_matrix
    from sklearn.metrics import accuracy_score, f1_score

    d = np.load(_path('pca_features.npz'))
    with open(_path('best_models.json')) as f:
        best = json.load(f)
    mlflow.set_tracking_uri(MLFLOW_URI)

    for m, info in best.items():
        n = info['n_pca']
        model = MLP1(d_in=n) if m == 'MLP-1' else MLP2(d_in=n)
        model.load_state_dict(torch.load(_path(f'best_{m}.pt')))
        preds = predict(model, d['Z_test'], n)
        acc = accuracy_score(d['y_test'], preds)
        f1 = f1_score(d['y_test'], preds, average='macro')
        rep = report(d['y_test'], preds, CLASSES)
        print(m, f'PCA {n}  test acc {acc:.3f}  test macro F1 {f1:.3f}')
        print(rep)

        cm_path = _path(f'confusion_matrix_{m}.png')
        rep_path = _path(f'classification_report_{m}.txt')
        save_confusion_matrix(d['y_test'], preds, CLASSES, cm_path, f'{m} (PCA {n}) - test set')
        with open(rep_path, 'w') as f:
            f.write(rep)
        with mlflow.start_run(run_id=info['run_id']):
            mlflow.log_metrics({'test_accuracy': acc, 'test_macro_f1': f1})
            mlflow.log_artifact(cm_path)
            mlflow.log_artifact(rep_path)


try:
    from airflow import DAG
    try:
        from airflow.providers.standard.operators.python import PythonOperator
    except ImportError:
        from airflow.operators.python import PythonOperator

    with DAG("fer2013_mlp_pipeline", start_date=datetime(2026, 1, 1),
             schedule=None, catchup=False, tags=['fer2013']) as dag:
        t1 = PythonOperator(task_id="download_data", python_callable=download)
        t2 = PythonOperator(task_id="check_data", python_callable=check)
        t3 = PythonOperator(task_id="preprocess_pca", python_callable=preprocess)
        t4 = PythonOperator(task_id="train_mlps", python_callable=train)
        t5 = PythonOperator(task_id="evaluate_mlps", python_callable=evaluate_models)
        t1 >> t2 >> t3 >> t4 >> t5
except ImportError:
    pass 


if __name__ == '__main__':
    download()
    check()
    preprocess()
    train()
    evaluate_models()
