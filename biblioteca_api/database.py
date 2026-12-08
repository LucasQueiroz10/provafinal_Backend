# Autor: Lucas Queiroz Costa
"""Camada de acesso ao banco de dados SQLite."""
import os
import sqlite3

from werkzeug.security import generate_password_hash

DB_PATH = os.environ.get(
    "BIBLIOTECA_DB",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "biblioteca.db"),
)


def get_connection():
    """Abre uma conexão com chaves estrangeiras ativas e linhas acessíveis por nome."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Cria as tabelas (se não existirem) e o administrador inicial."""
    conn = get_connection()
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS autores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            nacionalidade TEXT
        );

        CREATE TABLE IF NOT EXISTS livros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            ano INTEGER,
            autor_id INTEGER NOT NULL,
            FOREIGN KEY (autor_id) REFERENCES autores (id)
        );

        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            senha TEXT NOT NULL,
            perfil TEXT NOT NULL DEFAULT 'usuario'
                CHECK (perfil IN ('usuario', 'administrador'))
        );
        """
    )
    # Administrador inicial (necessário para testar o perfil "administrador").
    admin_email = os.environ.get("ADMIN_EMAIL", "admin@biblioteca.com")
    admin_senha = os.environ.get("ADMIN_SENHA", "admin123")
    existe = conn.execute(
        "SELECT id FROM usuarios WHERE email = ?", (admin_email,)
    ).fetchone()
    if not existe:
        conn.execute(
            "INSERT INTO usuarios (nome, email, senha, perfil) VALUES (?, ?, ?, ?)",
            ("Administrador", admin_email, generate_password_hash(admin_senha), "administrador"),
        )
    conn.commit()
    conn.close()
