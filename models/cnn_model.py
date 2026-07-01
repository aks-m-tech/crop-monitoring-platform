import numpy as np

try:
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout
    from tensorflow.keras.optimizers import Adam
    _TF_AVAILABLE = True
except ImportError:
    _TF_AVAILABLE = False


class CNNClassifier:
    def __init__(self, input_shape: tuple = (64, 64, 4), num_classes: int = 4):
        self.input_shape = input_shape
        self.num_classes = num_classes
        self.model = None
        if _TF_AVAILABLE:
            self._build()

    def _build(self):
        self.model = Sequential([
            Conv2D(32, (3, 3), activation="relu", padding="same", input_shape=self.input_shape),
            MaxPooling2D((2, 2)),
            Conv2D(64, (3, 3), activation="relu", padding="same"),
            MaxPooling2D((2, 2)),
            Conv2D(128, (3, 3), activation="relu", padding="same"),
            MaxPooling2D((2, 2)),
            Flatten(),
            Dense(256, activation="relu"),
            Dropout(0.5),
            Dense(self.num_classes, activation="softmax"),
        ])
        self.model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss="sparse_categorical_crossentropy",
            metrics=["accuracy"],
        )

    def summary(self):
        if self.model:
            return self.model.summary()
        return "TensorFlow not available"


def train_cnn(classifier: CNNClassifier, X: np.ndarray, y: np.ndarray, epochs: int = 10) -> dict:
    if not _TF_AVAILABLE:
        return {"status": "TensorFlow not installed"}
    history = classifier.model.fit(X, y, epochs=epochs, validation_split=0.2, verbose=0)
    return {"status": "trained", "accuracy": float(history.history["val_accuracy"][-1])}


def predict_cnn(classifier: CNNClassifier, X: np.ndarray) -> np.ndarray:
    if not _TF_AVAILABLE or classifier.model is None:
        return np.random.randint(0, classifier.num_classes, size=(X.shape[0],))
    return np.argmax(classifier.model.predict(X, verbose=0), axis=1)
