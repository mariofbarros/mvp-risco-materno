# Roteiro do vídeo (até 3 minutos)

**0:00 – 0:20 | Abertura e problema**
"Olá, sou o Mario. Meu MVP classifica o risco de uma gestação em baixo, médio ou alto a partir de seis sinais vitais: idade, pressão sistólica e diastólica, glicemia, temperatura e frequência cardíaca. Usei o dataset Maternal Health Risk, da UCI."

**0:20 – 1:15 | Notebook no Colab** (rolar o notebook já executado)
- Mostrar a carga pela URL raw do GitHub.
- Destacar o achado: 55% das linhas são duplicadas. "Removi as duplicatas para não vazar dados entre treino e teste. Com elas, a acurácia parecia 83%, mas é inflada."
- Holdout 80/20 estratificado; pipelines com padronização e normalização; validação cruzada repetida.
- Boxplot da linha de base e tabela do GridSearch: KNN, Árvore, Naive Bayes e SVM.
- "O modelo escolhido foi a Árvore de Decisão: 76% de acurácia e 96% de recall em alto risco, que é o erro mais grave de evitar."
- Exportação do pipeline em `model.pkl` e a seção de segurança (LGPD, pseudonimização, k-anonimato).

**1:15 – 2:15 | Aplicação rodando**
- Terminal: `cd api` e `python app.py`.
- Navegador em http://127.0.0.1:5000.
- Caso 1: valores padrão (25 anos, 120/80, glicemia 7) → **Baixo risco** (verde).
- Caso 2: 35 anos, 150/100, glicemia 15 → **Alto risco** (vermelho).
- Opcional: frequência cardíaca 7 → mensagem de validação da API.
- "O modelo é carregado uma única vez no back-end Flask, embarcado no próprio serviço."

**2:15 – 2:50 | Teste automatizado**
- Terminal: `pytest -v` → 7 testes passando.
- Abrir `tests/test_model.py`: "Os thresholds são acurácia ≥ 0,70, F1 macro ≥ 0,65 e recall de alto risco ≥ 0,85. Se alguém trocar o modelo por um pior, o teste falha e o modelo não vai para produção."

**2:50 – 3:00 | Fechamento**
"O código, o notebook e as instruções estão no repositório do GitHub. Obrigado!"
