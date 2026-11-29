"""Carga do modelo embarcado e funções de predição."""
from pathlib import Path
import pickle

import pandas as pd

MODEL_PATH = Path(__file__).parent / "model" / "model.pkl"

# Ordem e faixas válidas dos atributos (mesmas colunas usadas no treino).
FEATURE_RANGES = {
    "Age": (10, 70),
    "SystolicBP": (60, 200),
    "DiastolicBP": (40, 140),
    "BS": (3.0, 25.0),
    "BodyTemp": (95.0, 106.0),
    "HeartRate": (40, 200),
}


class ValidationError(ValueError):
    """Erro de validação dos dados de entrada."""


def load_model(path: Path = MODEL_PATH):
    """Carrega o pipeline treinado (scaler + modelo) a partir do arquivo pickle."""
    with open(path, "rb") as file:
        return pickle.load(file)


def validate_input(payload: dict) -> pd.DataFrame:
    """Valida o JSON recebido e devolve um DataFrame com uma linha, na ordem do treino."""
    if not isinstance(payload, dict):
        raise ValidationError("O corpo da requisição deve ser um objeto JSON.")
    values = {}
    for name, (low, high) in FEATURE_RANGES.items():
        if name not in payload:
            raise ValidationError(f"Campo obrigatório ausente: {name}.")
        try:
            value = float(payload[name])
        except (TypeError, ValueError):
            raise ValidationError(f"O campo {name} deve ser numérico.") from None
        if not low <= value <= high:
            raise ValidationError(f"O campo {name} deve estar entre {low} e {high}.")
        values[name] = value
    return pd.DataFrame([values], columns=list(FEATURE_RANGES))


def predict(model, payload: dict) -> str:
    """Retorna a classe de risco prevista para os dados de uma gestante."""
    return str(model.predict(validate_input(payload))[0])
