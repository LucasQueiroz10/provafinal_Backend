# Autor: Lucas Queiroz Costa
"""CRUD de livros (com JOIN em autores). Leitura: autenticado. Escrita: administrador."""
from flask import Blueprint, jsonify, request

from database import get_connection
from routes.auth import admin_required, token_required

livros_bp = Blueprint("livros", __name__, url_prefix="/livros")

SELECT_JOIN = """
    SELECT l.id, l.titulo, l.ano, l.autor_id,
           a.nome AS autor_nome, a.nacionalidade AS autor_nacionalidade
    FROM livros l
    INNER JOIN autores a ON a.id = l.autor_id
"""


def _formatar(linha):
    return {
        "id": linha["id"],
        "titulo": linha["titulo"],
        "ano": linha["ano"],
        "autor": {
            "id": linha["autor_id"],
            "nome": linha["autor_nome"],
            "nacionalidade": linha["autor_nacionalidade"],
        },
    }


def _buscar(conn, livro_id):
    return conn.execute(SELECT_JOIN + " WHERE l.id = ?", (livro_id,)).fetchone()


def _validar(dados, conn):
    """Retorna (titulo, ano, autor_id, resposta_de_erro)."""
    def erro(codigo, msg, tipo="Dados inválidos"):
        return None, None, None, (jsonify({"erro": tipo, "mensagem": msg}), codigo)

    if not isinstance(dados, dict):
        return erro(400, "Envie um corpo JSON.")
    titulo = dados.get("titulo")
    if not isinstance(titulo, str) or not titulo.strip():
        return erro(400, "O campo 'titulo' é obrigatório.")
    ano = dados.get("ano")
    if ano is not None and (isinstance(ano, bool) or not isinstance(ano, int)):
        return erro(400, "O campo 'ano' deve ser um número inteiro.")
    autor_id = dados.get("autor_id")
    if autor_id is None:
        return erro(400, "O campo 'autor_id' é obrigatório.")
    if isinstance(autor_id, bool) or not isinstance(autor_id, int):
        return erro(400, "O campo 'autor_id' deve ser um número inteiro.")
    if conn.execute("SELECT 1 FROM autores WHERE id = ?", (autor_id,)).fetchone() is None:
        return erro(404, f"Autor {autor_id} não existe.", "Não encontrado")
    return titulo.strip(), ano, autor_id, None


@livros_bp.route("", methods=["GET"])
@token_required
def listar():
    conn = get_connection()
    linhas = conn.execute(SELECT_JOIN + " ORDER BY l.id").fetchall()
    conn.close()
    return jsonify([_formatar(l) for l in linhas]), 200


@livros_bp.route("/<int:livro_id>", methods=["GET"])
@token_required
def consultar(livro_id):
    conn = get_connection()
    livro = _buscar(conn, livro_id)
    conn.close()
    if livro is None:
        return jsonify({"erro": "Não encontrado", "mensagem": f"Livro {livro_id} não encontrado."}), 404
    return jsonify(_formatar(livro)), 200


@livros_bp.route("", methods=["POST"])
@admin_required
def cadastrar():
    conn = get_connection()
    titulo, ano, autor_id, resp = _validar(request.get_json(silent=True), conn)
    if resp:
        conn.close()
        return resp
    cur = conn.execute("INSERT INTO livros (titulo, ano, autor_id) VALUES (?, ?, ?)", (titulo, ano, autor_id))
    conn.commit()
    livro = _buscar(conn, cur.lastrowid)
    conn.close()
    return jsonify(_formatar(livro)), 201


@livros_bp.route("/<int:livro_id>", methods=["PUT"])
@admin_required
def atualizar(livro_id):
    conn = get_connection()
    if _buscar(conn, livro_id) is None:
        conn.close()
        return jsonify({"erro": "Não encontrado", "mensagem": f"Livro {livro_id} não encontrado."}), 404
    titulo, ano, autor_id, resp = _validar(request.get_json(silent=True), conn)
    if resp:
        conn.close()
        return resp
    conn.execute("UPDATE livros SET titulo = ?, ano = ?, autor_id = ? WHERE id = ?", (titulo, ano, autor_id, livro_id))
    conn.commit()
    livro = _buscar(conn, livro_id)
    conn.close()
    return jsonify(_formatar(livro)), 200


@livros_bp.route("/<int:livro_id>", methods=["DELETE"])
@admin_required
def excluir(livro_id):
    conn = get_connection()
    if _buscar(conn, livro_id) is None:
        conn.close()
        return jsonify({"erro": "Não encontrado", "mensagem": f"Livro {livro_id} não encontrado."}), 404
    conn.execute("DELETE FROM livros WHERE id = ?", (livro_id,))
    conn.commit()
    conn.close()
    return jsonify({"mensagem": f"Livro {livro_id} excluído com sucesso."}), 200
