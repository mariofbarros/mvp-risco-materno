"""Teste de desempenho do modelo embarcado.

Este teste funciona como um "portão" de implantação: se o arquivo model.pkl
for substituído por um modelo que não atinja os thresholds abaixo, o teste
falha e o novo modelo não deve ser implantado.
"""
from pathlib import Path

import pandas as pd
import pytest
from sklearn.metrics import accuracy_score, f1_score, recall_score

from model_service import FEATURE_RANGES, load_model

GOLDEN_TEST_PATH = Path(__file__).resolve().parent.parent / "model" / "golden_test.csv"
TARGET = "RiskLevel"

# Requisitos de desempenho definidos para o modelo (conjunto de teste holdout).
MIN_ACCURACY = 0.70
MIN_F1_MACRO = 0.65
MIN_RECALL_HIGH_RISK = 0.85  # deixar passar gestante de alto risco é o erro mais grave


# Carrega o modelo e o conjunto de teste (holdout salvo pelo notebook) uma única vez
# e devolve (classes reais, classes previstas) para todos os testes abaixo.
@pytest.fixture(scope="module")
def predictions():
    model = load_model()
    golden = pd.read_csv(GOLDEN_TEST_PATH)
    X_test = golden[list(FEATURE_RANGES)]
    return golden[TARGET], model.predict(X_test)


def test_accuracy(predictions):
    y_true, y_pred = predictions
    assert accuracy_score(y_true, y_pred) >= MIN_ACCURACY


def test_f1_macro(predictions):
    y_true, y_pred = predictions
    assert f1_score(y_true, y_pred, average="macro") >= MIN_F1_MACRO


def test_recall_high_risk(predictions):
    y_true, y_pred = predictions
    # Recall só da classe "high risk": das gestantes de alto risco, quantas o modelo acertou.
    recall = recall_score(y_true, y_pred, labels=["high risk"], average="macro")
    assert recall >= MIN_RECALL_HIGH_RISK
