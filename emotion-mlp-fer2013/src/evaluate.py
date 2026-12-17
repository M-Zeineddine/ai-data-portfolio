import numpy as np
import torch
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.metrics import (accuracy_score, f1_score, classification_report,
                             confusion_matrix, ConfusionMatrixDisplay)


def evaluate(model, loader):
    model.eval()
    preds, labels = [], []
    with torch.no_grad():
        for X_batch, y_batch in loader:
            preds.append(model(X_batch).argmax(dim=1))
            labels.append(y_batch)
    preds = torch.cat(preds).numpy()
    labels = torch.cat(labels).numpy()
    return accuracy_score(labels, preds), f1_score(labels, preds, average='macro')


def predict(model, Z, n_pca):
    model.eval()
    with torch.no_grad():
        return model(torch.tensor(Z[:, :n_pca], dtype=torch.float32)).argmax(dim=1).numpy()


def report(y_true, y_pred, classes):
    return classification_report(y_true, y_pred, target_names=classes, digits=3)


def save_confusion_matrix(y_true, y_pred, classes, path, title=''):
    cm = confusion_matrix(y_true, y_pred, normalize='true')
    disp = ConfusionMatrixDisplay(cm, display_labels=classes)
    fig, ax = plt.subplots(figsize=(7, 6))
    disp.plot(ax=ax, cmap='Blues', values_format='.2f', colorbar=False)
    ax.set_title(title)
    plt.xticks(rotation=45)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def save_loss_curves(train_losses, val_losses, path, title=''):
    fig, ax = plt.subplots(figsize=(6, 4))
    epochs = np.arange(1, len(train_losses) + 1)
    ax.plot(epochs, train_losses, label='train loss')
    ax.plot(epochs, val_losses, label='validation loss')
    ax.set_xlabel('Epoch')
    ax.set_ylabel('Cross-entropy loss')
    ax.set_title(title)
    ax.legend()
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
