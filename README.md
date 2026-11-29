[![Status: Academic Project](https://img.shields.io/badge/Status-Academic_Project-orange)]()
[![Warning: Not for Production](https://img.shields.io/badge/Warning-Not_for_Production-red)]()
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/mariofbarros/mvp-risco-materno/blob/main/notebook/mvp_risco_materno.ipynb)

# Triagem de Risco Materno

Aplicação full stack que classifica o **risco de uma gestação** (baixo, médio ou alto) a partir de seis sinais vitais, usando um modelo de machine learning treinado com **Scikit-Learn**. O modelo é embarcado em um back-end **Flask** e consumido por um front-end em **HTML, CSS e JavaScript puro**.

MVP da disciplina **Engenharia de Sistemas de Software Inteligentes** (pós-graduação).

**Vídeo de apresentação:** _adicionar link aqui_

## Funcionalidades

- **Notebook de ML completo**: carga por URL, análise exploratória, limpeza, holdout, padronização e normalização em pipelines, validação cruzada, comparação de KNN, Árvore de Decisão, Naive Bayes e SVM, GridSearch e exportação do modelo.
- **Modelo embarcado**: o pipeline (`model.pkl`) é carregado uma única vez na inicialização da API.
- **Predição em tempo real**: o usuário informa os sinais vitais e o resultado aparece na tela, com cor por nível de risco.
- **Validação de entrada**: a API rejeita campos ausentes, não numéricos ou fora de faixas fisiológicas.
- **Portão de qualidade**: testes PyTest impedem a implantação de um modelo que não atinja os thresholds de desempenho.

## Dataset

[Maternal Health Risk – UCI ML Repository](https://archive.ics.uci.edu/dataset/863/maternal+health+risk) (CC BY 4.0): 1.014 registros coletados em hospitais e clínicas da zona rural de Bangladesh. Uma cópia está em [`data/maternal_health_risk.csv`](data/maternal_health_risk.csv) e é lida pelo notebook via URL raw.

| Atributo | Descrição | Unidade |
|---|---|---|
| `Age` | Idade da gestante | anos |
| `SystolicBP` / `DiastolicBP` | Pressão arterial sistólica / diastólica | mmHg |
| `BS` | Glicemia | mmol/L |
| `BodyTemp` | Temperatura corporal | °F |
| `HeartRate` | Frequência cardíaca | bpm |
| `RiskLevel` | Classe alvo: `low risk`, `mid risk`, `high risk` | – |

## Resultados do modelo

Antes de modelar, foram removidas **562 linhas duplicadas** (55% do dataset), que causariam vazamento entre treino e teste, e 2 registros com frequência cardíaca impossível. O modelo escolhido pela validação cruzada foi a **Árvore de Decisão** (`max_depth=4`, `class_weight="balanced"`):

| Métrica (teste holdout, 91 gestantes) | Valor |
|---|---|
| Acurácia | 0,758 |
| F1 macro | 0,697 |
| Recall da classe `high risk` | 0,957 |

Os detalhes, a comparação entre algoritmos e a análise dos resultados estão no [notebook](notebook/mvp_risco_materno.ipynb).

## Tecnologias

- **Machine Learning**: Python, Scikit-Learn, Pandas, Matplotlib, Seaborn (Google Colab)
- **Back-end**: Python, Flask
- **Front-end**: HTML5, CSS3, JavaScript (ES6+) com `fetch` nativo
- **Testes**: PyTest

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

## Pré-requisitos

- **Python 3.11** ou superior
- **Git**
- **Navegador** (Google Chrome, Firefox ou outro)

## Como executar

1. Clone o repositório e instale as dependências:

   ```bash
   git clone https://github.com/mariofbarros/mvp-risco-materno.git
   cd mvp-risco-materno/api
   python -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. Inicie a API:

   ```bash
   python app.py
   ```

3. Acesse **http://127.0.0.1:5000** no navegador (o Flask também serve o front-end). Outra opção é abrir `front/index.html` direto no navegador com a API rodando.

Exemplo de chamada direta à API:

```bash
curl -X POST http://127.0.0.1:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"Age": 35, "SystolicBP": 150, "DiastolicBP": 100, "BS": 15, "BodyTemp": 98, "HeartRate": 88}'
# {"label": "Alto risco", "risk": "high risk"}
```

> O `model.pkl` foi gerado com scikit-learn 1.9.1, versão fixada no `requirements.txt` para garantir compatibilidade na carga do pickle.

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

## Segurança e privacidade

O notebook traz uma seção sobre como aplicar práticas de desenvolvimento de software seguro ao problema: LGPD (dados de saúde são sensíveis), minimização, pseudonimização com HMAC, generalização e k-anonimato (com exemplo calculado sobre o dataset), validação de entrada na API e cuidados com a carga de arquivos pickle.

## ⚠️ Aviso

> **Projeto acadêmico**
>
> Este repositório contém um **projeto de pós-graduação** desenvolvido para fins educacionais, como **Prova de Conceito (PoC)**. Ele **não** é destinado a uso em produção nem a apoio a decisões clínicas reais.
>
> **Principais limitações:**
> - **Clínica:** o modelo foi treinado com poucos dados de uma única região e não substitui a avaliação de um profissional de saúde.
> - **Segurança:** a aplicação não tem autenticação, autorização, HTTPS nem criptografia de dados, que seriam obrigatórios para lidar com dados de saúde.
> - **Escalabilidade:** a arquitetura foi pensada para uso local, por um único usuário.
>
> **Uso:**
> Fique à vontade para estudar o código, mas não o implante em um ambiente real sem validação clínica, refatoração e auditoria de segurança.
