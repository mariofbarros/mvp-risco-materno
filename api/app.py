"""API Flask que serve o modelo de classificação de risco materno."""
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

from model_service import ValidationError, load_model, predict

FRONT_DIR = Path(__file__).resolve().parent.parent / "front"

RISK_LABELS = {
    "low risk": "Baixo risco",
    "mid risk": "Risco médio",
    "high risk": "Alto risco",
}


def create_app(model=None) -> Flask:
    """Cria a aplicação Flask com o modelo carregado uma única vez na inicialização."""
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

    @app.get("/<path:filename>")
    def front_files(filename):
        return send_from_directory(FRONT_DIR, filename)

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    @app.route("/predict", methods=["POST", "OPTIONS"])
    def predict_risk():
        if request.method == "OPTIONS":
            return "", 204
        try:
            risk = predict(app.config["MODEL"], request.get_json(silent=True))
        except ValidationError as error:
            return jsonify(error=str(error)), 400
        return jsonify(risk=risk, label=RISK_LABELS.get(risk, risk))

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=False)
