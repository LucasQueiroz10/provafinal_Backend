# Autor: Lucas Queiroz Costa
"""Ponto de entrada da API da Biblioteca."""
import os

from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException

from database import init_db
from routes.auth import auth_bp
from routes.autores import autores_bp
from routes.livros import livros_bp


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get(
        "SECRET_KEY", "chave-de-desenvolvimento-troque-em-producao-0123456789"
    )
    app.config["JWT_EXPIRACAO_MINUTOS"] = int(os.environ.get("JWT_EXPIRACAO_MINUTOS", 60))
    app.json.ensure_ascii = False
    app.json.sort_keys = False

    init_db()

    app.register_blueprint(auth_bp)
    app.register_blueprint(autores_bp)
    app.register_blueprint(livros_bp)

    @app.route("/")
    def index():
        return jsonify({"mensagem": "API da Biblioteca no ar", "autor": "Lucas Queiroz Costa"})

    # ---- Tratamento global de erros (respostas sempre em JSON) ----
    @app.errorhandler(HTTPException)
    def erro_http(e):
        return jsonify({"erro": e.name, "mensagem": e.description}), e.code

    @app.errorhandler(Exception)
    def erro_interno(e):
        app.logger.exception(e)
        return jsonify({"erro": "Internal Server Error", "mensagem": "Erro interno do servidor."}), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
