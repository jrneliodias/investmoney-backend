from dataclasses import dataclass
from typing import List, Dict, Tuple, Optional
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import KFold
from imblearn.over_sampling import SMOTE
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from inquiries.models.analysis_risk import AnalysisRisk


@dataclass
class ModelParameters:
    learning_rate: float = 0.001
    num_iterations: int = 1500
    batch_size: int = 50
    lambda_reg: float = 0.1
    random_state: int = 42


@dataclass
class ModelMetrics:
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    confusion_matrix: np.ndarray


class LogisticRegressionService:
    """Service for training and making predictions with Logistic Regression"""

    def __init__(self, features: List[str], target: str):
        self.features = features
        self.target = target
        self.scaler: Optional[StandardScaler] = None
        self.weights: Optional[np.ndarray] = None

    def _sigmoid(self, z: np.ndarray) -> np.ndarray:
        """Apply sigmoid function with numerical stability"""
        return 1 / (1 + np.exp(-np.clip(z, -250, 250)))

    def _prepare_data(self, data: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare data for model training"""
        X = data[self.features].values
        y = data[self.target].values

        if self.scaler is None:
            self.scaler = StandardScaler()
            X_scaled = self.scaler.fit_transform(X)
        else:
            X_scaled = self.scaler.transform(X)

        intercept = np.ones((X_scaled.shape[0], 1))
        return np.hstack((intercept, X_scaled)), y

    def train(self, data: pd.DataFrame, params: ModelParameters) -> ModelMetrics:
        """Train the logistic regression model"""
        X_scaled_intercept, y = self._prepare_data(data)
        self.weights = np.zeros(X_scaled_intercept.shape[1])

        # Stochastic Gradient Descent
        for _ in range(params.num_iterations):
            indices = np.random.permutation(X_scaled_intercept.shape[0])
            X_shuffled = X_scaled_intercept[indices]
            y_shuffled = y[indices]

            for start in range(0, X_shuffled.shape[0], params.batch_size):
                end = start + params.batch_size
                self._update_weights(
                    X_shuffled[start:end],
                    y_shuffled[start:end],
                    params
                )

        return self._calculate_metrics(X_scaled_intercept, y)

    def _update_weights(self, X_batch: np.ndarray, y_batch: np.ndarray, params: ModelParameters) -> None:
        """Update model weights using gradient descent"""
        y_pred = self._sigmoid(np.dot(X_batch, self.weights))
        gradient = np.dot(X_batch.T, (y_pred - y_batch)) / params.batch_size
        gradient[1:] += params.lambda_reg * self.weights[1:]
        self.weights -= params.learning_rate * gradient

    def predict(self, data: pd.DataFrame) -> pd.DataFrame:
        """Make predictions for new data"""
        if self.scaler is None or self.weights is None:
            raise ValueError("Model must be trained before making predictions")

        X_scaled_intercept, _ = self._prepare_data(data)
        probabilities = self._sigmoid(np.dot(X_scaled_intercept, self.weights))

        return pd.DataFrame({
            'Name': data.get('NOME', 'Unknown'),
            'Risk_Score': (1 - probabilities) * 1000
        })

    def _calculate_metrics(self, X: np.ndarray, y: np.ndarray) -> ModelMetrics:
        """Calculate model performance metrics"""
        probabilities = self._sigmoid(np.dot(X, self.weights))
        predictions = (probabilities >= 0.5).astype(int)

        return ModelMetrics(
            accuracy=accuracy_score(y, predictions),
            precision=precision_score(y, predictions, zero_division=0),
            recall=recall_score(y, predictions, zero_division=0),
            f1_score=f1_score(y, predictions, zero_division=0),
            confusion_matrix=confusion_matrix(y, predictions)
        )
    
    def model_to_dataframe():
        # Buscar todos os objetos do modelo AnalysisRisk
        queryset = AnalysisRisk.objects.all()

        # Converter o QuerySet em uma lista de dicionários
        data = list(queryset.values())

        # Criar o DataFrame a partir da lista de dicionários
        df = pd.DataFrame(data)

        return df
