# Autor: Lucas Queiroz Costa
"""CRUD de autores. Leitura: qualquer usuário autenticado. Escrita: administrador."""
from flask import Blueprint, jsonify, request

from database import get_connection
from routes.auth import admin_required, token_required

autores_bp = Blueprint("autores", __name__, url_prefix="/autores")


def _validar(dados):
    """Retorna (nome, nacionalidade, erro)."""
    if not isinstance(dados, dict):
        return None, None, "Envie um corpo JSON."
    nome = dados.get("nome")
    if not isinstance(nome, str) or not nome.strip():
        return None, None, "O campo 'nome' é obrigatório."
    nac = dados.get("nacionalidade")
    if nac is not None and not isinstance(nac, str):
        return None, None, "O campo 'nacionalidade' deve ser texto."
    return nome.strip(), (nac.strip() or None) if nac else None, None


def _buscar(conn, autor_id):
    return conn.execute("SELECT * FROM autores WHERE id = ?", (autor_id,)).fetchone()


@autores_bp.route("", methods=["GET"])
@token_required
def listar():
    conn = get_connection()
    linhas = conn.execute("SELECT * FROM autores ORDER BY id").fetchall()
    conn.close()
    return jsonify([dict(l) for l in linhas]), 200


@autores_bp.route("/<int:autor_id>", methods=["GET"])
@token_required
def consultar(autor_id):
    conn = get_connection()
    autor = _buscar(conn, autor_id)
    conn.close()
    if autor is None:
        return jsonify({"erro": "Não encontrado", "mensagem": f"Autor {autor_id} não encontrado."}), 404
    return jsonify(dict(autor)), 200


@autores_bp.route("", methods=["POST"])
@admin_required
def cadastrar():
    nome, nac, erro = _validar(request.get_json(silent=True))
    if erro:
        return jsonify({"erro": "Dados inválidos", "mensagem": erro}), 400
    conn = get_connection()
    cur = conn.execute("INSERT INTO autores (nome, nacionalidade) VALUES (?, ?)", (nome, nac))
    conn.commit()
    autor = _buscar(conn, cur.lastrowid)
    conn.close()
    return jsonify(dict(autor)), 201


@autores_bp.route("/<int:autor_id>", methods=["PUT"])
@admin_required
def atualizar(autor_id):
    conn = get_connection()
    if _buscar(conn, autor_id) is None:
        conn.close()
        return jsonify({"erro": "Não encontrado", "mensagem": f"Autor {autor_id} não encontrado."}), 404
    nome, nac, erro = _validar(request.get_json(silent=True))
    if erro:
        conn.close()
        return jsonify({"erro": "Dados inválidos", "mensagem": erro}), 400
    conn.execute("UPDATE autores SET nome = ?, nacionalidade = ? WHERE id = ?", (nome, nac, autor_id))
    conn.commit()
    autor = _buscar(conn, autor_id)
    conn.close()
    return jsonify(dict(autor)), 200


@autores_bp.route("/<int:autor_id>", methods=["DELETE"])
@admin_required
def excluir(autor_id):
    conn = get_connection()
    if _buscar(conn, autor_id) is None:
        conn.close()
        return jsonify({"erro": "Não encontrado", "mensagem": f"Autor {autor_id} não encontrado."}), 404
    em_uso = conn.execute("SELECT COUNT(*) FROM livros WHERE autor_id = ?", (autor_id,)).fetchone()[0]
    if em_uso:
        conn.close()
        return jsonify({"erro": "Conflito", "mensagem": f"Autor possui {em_uso} livro(s) cadastrado(s). Exclua os livros antes."}), 409
    conn.execute("DELETE FROM autores WHERE id = ?", (autor_id,))
    conn.commit()
    conn.close()
    return jsonify({"mensagem": f"Autor {autor_id} excluído com sucesso."}), 200
