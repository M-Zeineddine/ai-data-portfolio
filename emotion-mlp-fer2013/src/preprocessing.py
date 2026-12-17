import os
import numpy as np
from PIL import Image
from sklearn.model_selection import train_test_split
from sklearn.decomposition import PCA

# class ID = position in this list (order from the project brief)
CLASSES = ['angry', 'disgust', 'fear', 'happy', 'sad', 'surprise', 'neutral']


def download_data():
    """Download FER2013 from Kaggle with kagglehub and return the folder path."""
    import kagglehub
    return kagglehub.dataset_download("msambare/fer2013")


def load_images(folder):
    X, y = [], []
    for label, name in enumerate(CLASSES):
        class_folder = os.path.join(folder, name)
        for file in os.listdir(class_folder):
            img = Image.open(os.path.join(class_folder, file)).convert('L').resize((48, 48))
            X.append(np.array(img))
            y.append(label)
    return np.array(X), np.array(y)


def load_dataset(data_dir, cache_file='fer2013.npz'):
    """Load train/test images, using the .npz cache if it exists (reading the jpgs is slow)."""
    if os.path.exists(cache_file):
        data = np.load(cache_file)
        return data['X_train_full'], data['y_train_full'], data['X_test'], data['y_test']
    X_train_full, y_train_full = load_images(os.path.join(data_dir, 'train'))
    X_test, y_test = load_images(os.path.join(data_dir, 'test'))
    np.savez_compressed(cache_file, X_train_full=X_train_full, y_train_full=y_train_full,
                        X_test=X_test, y_test=y_test)
    return X_train_full, y_train_full, X_test, y_test


def check_data(X_train_full, y_train_full, X_test, y_test):
    """Simple sanity checks before training."""
    assert X_train_full.shape[1:] == (48, 48) and X_test.shape[1:] == (48, 48)
    assert len(X_train_full) == len(y_train_full) and len(X_test) == len(y_test)
    assert set(np.unique(y_train_full)) == set(range(len(CLASSES)))
    counts = np.bincount(y_train_full, minlength=len(CLASSES))
    return {name: int(c) for name, c in zip(CLASSES, counts)}


def split_and_normalize(X_train_full, y_train_full, X_test, val_size=0.15, seed=42):
    """Stratified train/val split, then flatten to 2304 and scale pixels to 0-1."""
    X_train, X_val, y_train, y_val = train_test_split(
        X_train_full, y_train_full, test_size=val_size, stratify=y_train_full, random_state=seed)
    X_train = X_train.reshape(len(X_train), 2304).astype('float32') / 255
    X_val = X_val.reshape(len(X_val), 2304).astype('float32') / 255
    X_test = X_test.reshape(len(X_test), 2304).astype('float32') / 255
    return X_train, X_val, y_train, y_val, X_test


def fit_pca(X_train, X_val, X_test, n_components=300, seed=42):
    """Fit PCA on the training set only, then transform train, val and test."""
    pca = PCA(n_components=n_components, random_state=seed)
    pca.fit(X_train)
    return pca, pca.transform(X_train), pca.transform(X_val), pca.transform(X_test)
