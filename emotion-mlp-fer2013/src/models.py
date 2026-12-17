import torch.nn as nn


class MLP1(nn.Module):
    def __init__(self, d_in, h1=128, p=0.2, n_classes=7):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(d_in, h1), nn.ReLU(), nn.Dropout(p),
            nn.Linear(h1, n_classes)
        )

    def forward(self, x):
        return self.net(x)


class MLP2(nn.Module):
    def __init__(self, d_in, h1=256, h2=128, p=0.3, n_classes=7):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(d_in, h1), nn.ReLU(), nn.Dropout(p),
            nn.Linear(h1, h2), nn.ReLU(), nn.Dropout(p),
            nn.Linear(h2, n_classes)
        )

    def forward(self, x):
        return self.net(x)


def count_params(model):
    return sum(p.numel() for p in model.parameters())
