"""API Flask que serve o modelo de classificação de risco materno."""
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

from model_service import ValidationError, load_model, predict

# Pasta do front-end (../front), servida pela própria API para rodar tudo com um só comando.
FRONT_DIR = Path(__file__).resolve().parent.parent / "front"

# Converte a classe devolvida pelo modelo em um rótulo amigável para exibir na tela.
RISK_LABELS = {
    "low risk": "Low risk",
    "mid risk": "Mid risk",
    "high risk": "High risk",
}


def create_app(model=None) -> Flask:
    """Cria a aplicação Flask com o modelo carregado uma única vez na inicialização.

    O parâmetro `model` permite injetar outro modelo (útil em testes); se não for
    informado, o model.pkl embarcado é carregado.
    """
    # static_folder=None desativa a rota /static padrão; os arquivos do front
    # são servidos pela rota front_files abaixo.
    app = Flask(__name__, static_folder=None)
    app.config["MODEL"] = model if model is not None else load_model()

    @app.after_request
    def add_cors_headers(response):
        # Permite abrir o front-end diretamente do arquivo (file://) ou de outra porta.
        response.headers["Access-Control-Allow-Origin"] = "*"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
        return response

    @app.get("/")
    def index():
        return send_from_directory(FRONT_DIR, "index.html")

    # Serve styles.css, script.js etc. send_from_directory impede acesso fora de FRONT_DIR.
    @app.get("/<path:filename>")
    def front_files(filename):
        return send_from_directory(FRONT_DIR, filename)

    # Rota simples para verificar se a API está no ar.
    @app.get("/health")
    def health():
        return jsonify(status="ok")

    @app.route("/predict", methods=["POST", "OPTIONS"])
    def predict_risk():
        # Requisição de "preflight" do CORS feita pelo navegador antes do POST.
        if request.method == "OPTIONS":
            return "", 204
        try:
            # silent=True devolve None para corpo inválido; a validação trata esse caso.
            risk = predict(app.config["MODEL"], request.get_json(silent=True))
        except ValidationError as error:
            # Dados inválidos: responde 400 com a mensagem explicando o problema.
            return jsonify(error=str(error)), 400
        return jsonify(risk=risk, label=RISK_LABELS.get(risk, risk))

    return app


# Execução local: python app.py e acessar http://127.0.0.1:5000
if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=False)
