# MVP – Classificação do Risco Materno

MVP da disciplina **Engenharia de Sistemas de Software Inteligentes** (pós-graduação). O projeto treina um modelo de machine learning que classifica o **risco de uma gestação** (baixo, médio ou alto) a partir de seis sinais vitais e o disponibiliza em uma aplicação full stack simples.

- **Dataset:** [Maternal Health Risk – UCI ML Repository](https://archive.ics.uci.edu/dataset/863/maternal+health+risk) (CC BY 4.0), copiado em [`data/maternal_health_risk.csv`](data/maternal_health_risk.csv).
- **Notebook (Colab):** [`notebook/mvp_risco_materno.ipynb`](notebook/mvp_risco_materno.ipynb)
  [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/mariofbarros/mvp-risco-materno/blob/main/notebook/mvp_risco_materno.ipynb)
- **Vídeo de apresentação:** _adicionar link aqui_

## Estrutura

```
mvp-risco-materno/
├── data/                     # dataset (lido pelo notebook via URL raw)
├── notebook/                 # notebook do processo de ML (Colab)
├── api/                      # back-end Flask
│   ├── app.py                # rotas: /, /health, /predict
│   ├── model_service.py      # carga do modelo e validação da entrada
│   ├── model/
│   │   ├── model.pkl         # pipeline exportado pelo notebook (embarcado)
│   │   └── golden_test.csv   # conjunto de teste (holdout) usado no PyTest
│   ├── tests/                # testes PyTest (desempenho do modelo e API)
│   └── requirements.txt
└── front/                    # front-end HTML, CSS e JavaScript
```

## Resultados do modelo

Depois de remover **562 linhas duplicadas** (55% do dataset, que causariam vazamento entre treino e teste) e 2 registros com frequência cardíaca impossível, foram comparados KNN, Árvore de Decisão, Naive Bayes e SVM, com padronização e normalização dentro de pipelines, validação cruzada estratificada repetida e GridSearch. O modelo escolhido foi a **Árvore de Decisão** (`max_depth=4`, `class_weight="balanced"`):

| Métrica (teste holdout, 91 gestantes) | Valor |
|---|---|
| Acurácia | 0,758 |
| F1 macro | 0,697 |
| Recall da classe `high risk` | 0,957 |

## Como executar

Pré-requisito: Python 3.11 ou superior.

```bash
cd api
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Acesse **http://127.0.0.1:5000** no navegador (o Flask também serve o front-end). Outra opção é abrir `front/index.html` direto no navegador com a API rodando.

Exemplo de chamada direta à API:

```bash
curl -X POST http://127.0.0.1:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"Age": 35, "SystolicBP": 150, "DiastolicBP": 100, "BS": 15, "BodyTemp": 98, "HeartRate": 88}'
# {"label": "Alto risco", "risk": "high risk"}
```

## Teste automatizado do modelo

```bash
cd api
pytest -v
```

`tests/test_model.py` carrega o `model.pkl` e avalia as predições no conjunto de teste guardado (`golden_test.csv`). O teste **falha** se o modelo não atingir os requisitos mínimos abaixo, o que impede a implantação de um modelo substituto com desempenho inferior:

| Métrica | Threshold | Justificativa |
|---|---|---|
| Acurácia | ≥ 0,70 | desempenho geral mínimo |
| F1 macro | ≥ 0,65 | equilíbrio entre as três classes, apesar do desbalanceamento |
| Recall `high risk` | ≥ 0,85 | não deixar passar gestantes de alto risco, o erro mais grave |

`tests/test_api.py` verifica a integração do modelo com a API e a validação das entradas.

> O `model.pkl` foi gerado com scikit-learn 1.9.1, versão fixada no `requirements.txt` para garantir compatibilidade na carga do pickle.

## Segurança e privacidade

O notebook traz uma seção sobre como aplicar práticas de desenvolvimento de software seguro ao problema: LGPD (dados de saúde são sensíveis), minimização, pseudonimização com HMAC, generalização e k-anonimato (com exemplo calculado sobre o dataset), validação de entrada na API e cuidados com a carga de arquivos pickle.

> Ferramenta acadêmica de apoio à triagem. Não substitui a avaliação de um profissional de saúde.
