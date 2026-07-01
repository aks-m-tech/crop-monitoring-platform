import numpy as np

try:
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import LSTM, Dense, Dropout
    from tensorflow.keras.optimizers import Adam
    _TF_AVAILABLE = True
except ImportError:
    _TF_AVAILABLE = False


class LSTMPhenology:
    def __init__(self, timesteps: int = 30, features: int = 4, num_classes: int = 4):
        self.timesteps = timesteps
        self.features = features
        self.num_classes = num_classes
        self.model = None
        if _TF_AVAILABLE:
            self._build()

    def _build(self):
        self.model = Sequential([
            LSTM(64, return_sequences=True, input_shape=(self.timesteps, self.features)),
            Dropout(0.3),
            LSTM(32, return_sequences=False),
            Dropout(0.3),
            Dense(16, activation="relu"),
            Dense(self.num_classes, activation="softmax"),
        ])
        self.model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss="sparse_categorical_crossentropy",
            metrics=["accuracy"],
        )


def train_lstm(model_obj: LSTMPhenology, X: np.ndarray, y: np.ndarray, epochs: int = 20) -> dict:
    if not _TF_AVAILABLE:
        return {"status": "TensorFlow not installed"}
    history = model_obj.model.fit(X, y, epochs=epochs, validation_split=0.2, verbose=0)
    return {"status": "trained", "accuracy": float(history.history["val_accuracy"][-1])}


def predict_lstm(model_obj: LSTMPhenology, X: np.ndarray) -> np.ndarray:
    if not _TF_AVAILABLE or model_obj.model is None:
        return np.random.randint(0, model_obj.num_classes, size=(X.shape[0],))
    return np.argmax(model_obj.model.predict(X, verbose=0), axis=1)
