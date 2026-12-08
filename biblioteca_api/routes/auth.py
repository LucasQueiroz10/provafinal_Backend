# Autor: Lucas Queiroz Costa
"""Autenticação (cadastro, login, perfil) e decoradores de proteção JWT."""
import re
import sqlite3
from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt
from flask import Blueprint, current_app, g, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

from database import get_connection

auth_bp = Blueprint("auth", __name__)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PERFIS = ("usuario", "administrador")


def gerar_token(usuario):
    agora = datetime.now(timezone.utc)
    payload = {
        "sub": str(usuario["id"]),
        "perfil": usuario["perfil"],
        "iat": agora,
        "exp": agora + timedelta(minutes=current_app.config["JWT_EXPIRACAO_MINUTOS"]),
    }
    return jwt.encode(payload, current_app.config["SECRET_KEY"], algorithm="HS256")


def token_required(f):
    """Exige um JWT válido no cabeçalho Authorization: Bearer <token>."""

    @wraps(f)
    def wrapper(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        partes = header.split()
        if len(partes) != 2 or partes[0].lower() != "bearer":
            return jsonify({"erro": "Não autenticado", "mensagem": "Token ausente. Envie 'Authorization: Bearer <token>'."}), 401
        try:
            payload = jwt.decode(partes[1], current_app.config["SECRET_KEY"], algorithms=["HS256"])
        except jwt.ExpiredSignatureError:
            return jsonify({"erro": "Não autenticado", "mensagem": "Token expirado."}), 401
        except jwt.InvalidTokenError:
            return jsonify({"erro": "Não autenticado", "mensagem": "Token inválido."}), 401

        conn = get_connection()
        usuario = conn.execute(
            "SELECT id, nome, email, perfil FROM usuarios WHERE id = ?", (payload["sub"],)
        ).fetchone()
        conn.close()
        if usuario is None:
            return jsonify({"erro": "Não autenticado", "mensagem": "Usuário do token não existe mais."}), 401
        g.usuario = dict(usuario)
        return f(*args, **kwargs)

    return wrapper


def admin_required(f):
    """Exige JWT válido E perfil 'administrador'."""

    @wraps(f)
    @token_required
    def wrapper(*args, **kwargs):
        if g.usuario["perfil"] != "administrador":
            return jsonify({"erro": "Acesso negado", "mensagem": "Apenas administradores podem executar esta operação."}), 403
        return f(*args, **kwargs)

    return wrapper


@auth_bp.route("/cadastro", methods=["POST"])
def cadastro():
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return jsonify({"erro": "Requisição inválida", "mensagem": "Envie um corpo JSON."}), 400

    nome = str(dados.get("nome") or "").strip()
    email = str(dados.get("email") or "").strip().lower()
    senha = str(dados.get("senha") or "")

    faltando = [c for c, v in (("nome", nome), ("email", email), ("senha", senha)) if not v]
    if faltando:
        return jsonify({"erro": "Dados inválidos", "mensagem": f"Campos obrigatórios ausentes: {', '.join(faltando)}."}), 400
    if not EMAIL_RE.match(email):
        return jsonify({"erro": "Dados inválidos", "mensagem": "E-mail inválido."}), 400
    if len(senha) < 6:
        return jsonify({"erro": "Dados inválidos", "mensagem": "A senha deve ter ao menos 6 caracteres."}), 400

    # Todo cadastro público nasce como 'usuario'. Somente um administrador
    # autenticado pode criar outro administrador (evita escalada de privilégio).
    perfil = "usuario"
    perfil_pedido = dados.get("perfil")
    if perfil_pedido is not None:
        if perfil_pedido not in PERFIS:
            return jsonify({"erro": "Dados inválidos", "mensagem": "Perfil deve ser 'usuario' ou 'administrador'."}), 400
        if perfil_pedido == "administrador":
            header = request.headers.get("Authorization", "").split()
            try:
                payload = jwt.decode(header[1], current_app.config["SECRET_KEY"], algorithms=["HS256"])
                if payload.get("perfil") != "administrador":
                    raise jwt.InvalidTokenError
            except (IndexError, jwt.InvalidTokenError):
                return jsonify({"erro": "Acesso negado", "mensagem": "Apenas um administrador autenticado pode criar outro administrador."}), 403
            perfil = "administrador"

    conn = get_connection()
    try:
        cur = conn.execute(
            "INSERT INTO usuarios (nome, email, senha, perfil) VALUES (?, ?, ?, ?)",
            (nome, email, generate_password_hash(senha), perfil),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        return jsonify({"erro": "Conflito", "mensagem": "E-mail já cadastrado."}), 409
    finally:
        conn.close()

    return jsonify({"mensagem": "Usuário cadastrado com sucesso.",
                    "usuario": {"id": cur.lastrowid, "nome": nome, "email": email, "perfil": perfil}}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return jsonify({"erro": "Requisição inválida", "mensagem": "Envie um corpo JSON."}), 400

    email = str(dados.get("email") or "").strip().lower()
    senha = str(dados.get("senha") or "")
    if not email or not senha:
        return jsonify({"erro": "Dados inválidos", "mensagem": "Informe email e senha."}), 400

    conn = get_connection()
    usuario = conn.execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()
    conn.close()
    if usuario is None or not check_password_hash(usuario["senha"], senha):
        return jsonify({"erro": "Não autenticado", "mensagem": "E-mail ou senha incorretos."}), 401

    return jsonify({"mensagem": "Login realizado com sucesso.",
                    "token": gerar_token(usuario), "tipo": "Bearer",
                    "perfil": usuario["perfil"]}), 200


@auth_bp.route("/perfil", methods=["GET"])
@token_required
def perfil():
    return jsonify(g.usuario), 200
