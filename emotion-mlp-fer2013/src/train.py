import time
import torch
import torch.nn as nn
from torch.utils.data import TensorDataset, DataLoader

from models import MLP1, MLP2, count_params
from evaluate import evaluate


def make_loaders(Z_train, y_train, Z_val, y_val, n_pca, batch_size=64):
    X_tr = torch.tensor(Z_train[:, :n_pca], dtype=torch.float32)
    X_va = torch.tensor(Z_val[:, :n_pca], dtype=torch.float32)
    y_tr = torch.tensor(y_train, dtype=torch.long)
    y_va = torch.tensor(y_val, dtype=torch.long)
    train_loader = DataLoader(TensorDataset(X_tr, y_tr), batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(TensorDataset(X_va, y_va), batch_size=batch_size)
    return train_loader, val_loader


def train_model(model, train_loader, val_loader, epochs=20, lr=1e-3, weight_decay=0, verbose=False):
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=weight_decay)
    train_losses, val_losses = [], []
    for epoch in range(epochs):
        model.train()
        total = 0
        for X_batch, y_batch in train_loader:
            optimizer.zero_grad()
            loss = criterion(model(X_batch), y_batch)
            loss.backward()
            optimizer.step()
            total += loss.item() * len(X_batch)
        train_losses.append(total / len(train_loader.dataset))

        model.eval()
        total = 0
        with torch.no_grad():
            for X_batch, y_batch in val_loader:
                total += criterion(model(X_batch), y_batch).item() * len(X_batch)
        val_losses.append(total / len(val_loader.dataset))
        if verbose:
            print(f"epoch {epoch + 1}: train loss {train_losses[-1]:.3f}   val loss {val_losses[-1]:.3f}")
    return train_losses, val_losses


def run_experiment(Z_train, y_train, Z_val, y_val, model_type, n_pca,
                   lr=1e-3, weight_decay=0, p=None, epochs=20, seed=42):
    dropout = (0.2 if model_type == 'MLP-1' else 0.3) if p is None else p
    torch.manual_seed(seed)
    train_loader, val_loader = make_loaders(Z_train, y_train, Z_val, y_val, n_pca)
    model = MLP1(d_in=n_pca, p=dropout) if model_type == 'MLP-1' else MLP2(d_in=n_pca, p=dropout)

    t0 = time.time()
    train_losses, val_losses = train_model(model, train_loader, val_loader, epochs, lr, weight_decay)
    train_time = time.time() - t0

    val_acc, val_f1 = evaluate(model, val_loader)
    return {'model_type': model_type, 'n_pca': n_pca, 'lr': lr, 'weight_decay': weight_decay,
            'dropout': dropout, 'epochs': epochs, 'params': count_params(model), 'time': train_time,
            'val_acc': val_acc, 'val_f1': val_f1, 'model': model,
            'train_losses': train_losses, 'val_losses': val_losses}
