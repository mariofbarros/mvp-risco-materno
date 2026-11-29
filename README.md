[![Status: Academic Project](https://img.shields.io/badge/Status-Academic_Project-orange)]()
[![Warning: Not for Production](https://img.shields.io/badge/Warning-Not_for_Production-red)]()
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/mariofbarros/mvp-risco-materno/blob/main/notebook/mvp_risco_materno.ipynb)

# Maternal Health Risk Triage

A full stack application that classifies the **risk level of a pregnancy** (low, mid or high) from six vital signs, using a machine learning model trained with **Scikit-Learn**. The model is embedded in a **Flask** back-end and consumed by a **Vanilla JavaScript**, **HTML5** and **CSS3** front-end.

MVP for the **Intelligent Software Systems Engineering** course (postgraduate program).

**Presentation video:** _add link here_

## Features

- **Complete ML notebook**: data loading from a URL, exploratory analysis, data cleaning, holdout split, standardization and normalization inside pipelines, cross-validation, comparison of KNN, Decision Tree, Naive Bayes and SVM, GridSearch and model export.
- **Embedded model**: the trained pipeline (`model.pkl`) is loaded once when the API starts.
- **Real-time prediction**: the user enters the vital signs and the result is shown on screen, color-coded by risk level.
- **Input validation**: the API rejects missing, non-numeric or out-of-range fields.
- **Quality gate**: PyTest tests block the deployment of a model that does not meet the performance thresholds.

## Dataset

[Maternal Health Risk – UCI ML Repository](https://archive.ics.uci.edu/dataset/863/maternal+health+risk) (CC BY 4.0): 1,014 records collected from hospitals and clinics in rural Bangladesh. A copy is stored in [`data/maternal_health_risk.csv`](data/maternal_health_risk.csv) and loaded by the notebook through its raw URL.

| Feature | Description | Unit |
|---|---|---|
| `Age` | Age of the pregnant woman | years |
| `SystolicBP` / `DiastolicBP` | Systolic / diastolic blood pressure | mmHg |
| `BS` | Blood sugar | mmol/L |
| `BodyTemp` | Body temperature | °F |
| `HeartRate` | Resting heart rate | bpm |
| `RiskLevel` | Target: `low risk`, `mid risk`, `high risk` | – |

## Model Results

Before modeling, **562 duplicate rows** (55% of the dataset) were removed, since they would leak data between the training and test sets, along with 2 records with an impossible heart rate. Cross-validation selected a **Decision Tree** (`max_depth=4`, `class_weight="balanced"`):

| Metric (holdout test set, 91 patients) | Value |
|---|---|
| Accuracy | 0.758 |
| Macro F1 | 0.697 |
| Recall of `high risk` | 0.957 |

The full model comparison and the analysis of the results are in the [notebook](notebook/mvp_risco_materno.ipynb) (written in Portuguese).

## Tech Stack

- **Machine Learning**: Python, Scikit-Learn, Pandas, Matplotlib, Seaborn (Google Colab)
- **Back-end**: Python, Flask
- **Front-end**: HTML5, CSS3, Vanilla JavaScript (ES6+) with the native `fetch` API
- **Testing**: PyTest

## Project Structure

```
mvp-risco-materno/
├── data/                     # dataset (loaded by the notebook via raw URL)
├── notebook/                 # ML notebook (Colab)
├── api/                      # Flask back-end
│   ├── app.py                # routes: /, /health, /predict
│   ├── model_service.py      # model loading and input validation
│   ├── model/
│   │   ├── model.pkl         # pipeline exported by the notebook (embedded)
│   │   └── golden_test.csv   # holdout test set used by PyTest
│   ├── tests/                # PyTest tests (model performance and API)
│   └── requirements.txt
└── front/                    # HTML, CSS and JavaScript front-end
```

## Prerequisites

- **Python 3.11** or later
- **Git**
- **Web browser** (Google Chrome, Firefox or any other)

## Setup Guide

1. Clone the repository and install the dependencies:

   ```bash
   git clone https://github.com/mariofbarros/mvp-risco-materno.git
   cd mvp-risco-materno/api
   python -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. Start the API:

   ```bash
   python app.py
   ```

3. Open **http://127.0.0.1:5000** in your browser (Flask also serves the front-end). Alternatively, open `front/index.html` directly in the browser while the API is running.

Calling the API directly:

```bash
curl -X POST http://127.0.0.1:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"Age": 35, "SystolicBP": 150, "DiastolicBP": 100, "BS": 15, "BodyTemp": 98, "HeartRate": 88}'
# {"label": "Alto risco", "risk": "high risk"}
```

> `model.pkl` was generated with scikit-learn 1.9.1, the version pinned in `requirements.txt` to keep the pickle loadable.

## Automated Model Test

```bash
cd api
pytest -v
```

`tests/test_model.py` loads `model.pkl` and evaluates its predictions on the stored holdout test set (`golden_test.csv`). The test **fails** if the model does not meet the minimum requirements below, which prevents a worse replacement model from being deployed:

| Metric | Threshold | Rationale |
|---|---|---|
| Accuracy | ≥ 0.70 | minimum overall performance |
| Macro F1 | ≥ 0.65 | balance across the three classes despite class imbalance |
| Recall of `high risk` | ≥ 0.85 | missing a high-risk pregnancy is the most serious error |

`tests/test_api.py` checks the model integration with the API and the input validation.

## Security and Privacy

The notebook includes a section on applying secure software development practices to this problem: Brazil's LGPD (health data is sensitive personal data), data minimization, pseudonymization with HMAC, generalization and k-anonymity (with an example computed on the dataset), API input validation and safe loading of pickle files.

## ⚠️ Disclaimer

> **Academic Project Notice**
>
> This repository contains a **postgraduate project** developed for educational purposes and as a **Proof of Concept (PoC)**. It is **not** intended for production use or to support real clinical decisions.
>
> **Key Limitations:**
> - **Clinical:** the model was trained on a small dataset from a single region and does not replace the assessment of a healthcare professional.
> - **Security:** the application lacks authentication, authorization, HTTPS and data encryption, all of which would be required to handle health data.
> - **Scalability:** the architecture is designed for a single-user, local environment.
>
> **Usage:**
> Feel free to review the code for educational insights, but please do not deploy it in a live environment without clinical validation, significant refactoring and a security audit.
