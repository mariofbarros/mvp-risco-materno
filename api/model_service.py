"""Carga do modelo embarcado e funções de predição."""
from pathlib import Path
import pickle

import pandas as pd

# Pipeline (scaler + modelo) exportado pelo notebook.
MODEL_PATH = Path(__file__).parent / "model" / "model.pkl"

# Ordem e faixas válidas dos atributos (mesmas colunas usadas no treino).
# As faixas barram valores fisiologicamente impossíveis (ex.: HeartRate = 7),
# já que o modelo não sabe lidar com dados muito fora do que viu no treino.
# BodyTemp está em Fahrenheit, como no dataset original.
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
    """Carrega o pipeline treinado (scaler + modelo) a partir do arquivo pickle.

    Atenção: o pickle depende da versão do scikit-learn usada no treino
    (fixada em requirements.txt). Só carregue arquivos de origem confiável.
    """
    with open(path, "rb") as file:
        return pickle.load(file)


def validate_input(payload: dict) -> pd.DataFrame:
    """Valida o JSON recebido e devolve um DataFrame com uma linha, na ordem do treino."""
    if not isinstance(payload, dict):
        raise ValidationError("The request body must be a JSON object.")
    values = {}
    # Percorre os campos na ordem do treino, checando presença, tipo e faixa.
    for name, (low, high) in FEATURE_RANGES.items():
        if name not in payload:
            raise ValidationError(f"Missing required field: {name}.")
        try:
            # Aceita números ou textos numéricos ("35"); qualquer outra coisa é erro.
            value = float(payload[name])
        except (TypeError, ValueError):
            raise ValidationError(f"Field {name} must be numeric.") from None
        if not low <= value <= high:
            raise ValidationError(f"Field {name} must be between {low} and {high}.")
        values[name] = value
    # O modelo espera um DataFrame com as colunas na mesma ordem usada no treino.
    return pd.DataFrame([values], columns=list(FEATURE_RANGES))


def predict(model, payload: dict) -> str:
    """Retorna a classe de risco prevista para os dados de uma gestante."""
    # predict devolve um array com uma previsão por linha; pegamos a única linha.
    # str() converte o tipo do numpy para texto, que pode ser serializado em JSON.
    return str(model.predict(validate_input(payload))[0])
