# Autor: Lucas Queiroz Costa
"""Executa os 16 cenários obrigatórios e gera evidencias/evidencias_testes.md.

Uso:  python testes/executar_testes.py
Usa um banco temporário (biblioteca_teste.db) para não alterar o biblioteca.db.
"""
import json
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

DB_TESTE = os.path.join(RAIZ, "biblioteca_teste.db")
if os.path.exists(DB_TESTE):
    os.remove(DB_TESTE)
os.environ["BIBLIOTECA_DB"] = DB_TESTE

from app import create_app  # noqa: E402

client = create_app().test_client()
linhas, resultados = [], []


def chamar(num, titulo, metodo, url, esperado, corpo=None, token=None):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    resp = client.open(url, method=metodo, json=corpo, headers=headers)
    dados = resp.get_json()
    ok = resp.status_code == esperado
    resultados.append(ok)
    exibir = dados
    if dados and isinstance(dados, dict) and "token" in dados:
        exibir = {**dados, "token": dados["token"][:25] + "...(truncado)"}
    linhas.append(f"### Teste {num} - {titulo}\n")
    linhas.append(f"- **Requisição:** `{metodo} {url}`" + (" (com token)" if token else " (sem token)"))
    if corpo is not None:
        linhas.append(f"- **Corpo enviado:** `{json.dumps(corpo, ensure_ascii=False)}`")
    linhas.append(f"- **Status esperado:** {esperado} | **Status obtido:** {resp.status_code} | **Resultado:** {'PASSOU ✅' if ok else 'FALHOU ❌'}")
    linhas.append("- **Resposta:**\n\n```json\n" + json.dumps(exibir, ensure_ascii=False, indent=2) + "\n```\n")
    return dados


# ---- Preparação: admin semeado + usuário comum ----
adm = chamar("prep-1", "Login do administrador (semeado)", "POST", "/login", 200,
             {"email": "admin@biblioteca.com", "senha": "admin123"})
tk_admin = adm["token"]

# 10
chamar(10, "Cadastrar um usuário", "POST", "/cadastro", 201,
       {"nome": "Maria Leitora", "email": "maria@email.com", "senha": "senha123"})
# 11
login = chamar(11, "Realizar login e obter o JWT", "POST", "/login", 200,
               {"email": "maria@email.com", "senha": "senha123"})
tk_user = login["token"]
# 12
chamar(12, "Acessar /perfil com token válido", "GET", "/perfil", 200, token=tk_user)
# 13
chamar(13, "Tentar acessar /perfil sem token", "GET", "/perfil", 401)

# 1
a = chamar(1, "Cadastrar um autor", "POST", "/autores", 201,
           {"nome": "Machado de Assis", "nacionalidade": "Brasileira"}, tk_admin)
aid = a["id"]
chamar("1b", "Cadastrar segundo autor (para o teste de exclusão)", "POST", "/autores", 201,
       {"nome": "Autor Temporário", "nacionalidade": "Portuguesa"}, tk_admin)
# 2
chamar(2, "Consultar todos os autores", "GET", "/autores", 200, token=tk_user)
# 3
chamar(3, "Consultar um autor pelo identificador", "GET", f"/autores/{aid}", 200, token=tk_user)
# 4
chamar(4, "Atualizar um autor", "PUT", f"/autores/{aid}", 200,
       {"nome": "Joaquim Maria Machado de Assis", "nacionalidade": "Brasileira"}, tk_admin)

# 14
chamar(14, "Tentar cadastrar um livro como usuário comum (403)", "POST", "/livros", 403,
       {"titulo": "Dom Casmurro", "ano": 1899, "autor_id": aid}, tk_user)
# 15
l = chamar(15, "Cadastrar um livro como administrador", "POST", "/livros", 201,
           {"titulo": "Dom Casmurro", "ano": 1899, "autor_id": aid}, tk_admin)
lid = l["id"]
chamar("6", "Cadastrar um livro relacionado a um autor (2º livro)", "POST", "/livros", 201,
       {"titulo": "Memórias Póstumas de Brás Cubas", "ano": 1881, "autor_id": aid}, tk_admin)
l3 = chamar("6b", "Cadastrar livro temporário (para o teste de exclusão)", "POST", "/livros", 201,
            {"titulo": "Livro Temporário", "ano": 2000, "autor_id": aid}, tk_admin)
# 7
chamar(7, "Consultar livros com informações dos autores (JOIN)", "GET", "/livros", 200, token=tk_user)
chamar("7b", "Consultar um livro específico com dados do autor", "GET", f"/livros/{lid}", 200, token=tk_user)
# 8
chamar(8, "Atualizar um livro", "PUT", f"/livros/{lid}", 200,
       {"titulo": "Dom Casmurro (edição revisada)", "ano": 1900, "autor_id": aid}, tk_admin)
# 9
chamar(9, "Excluir um livro", "DELETE", f"/livros/{l3['id']}", 200, token=tk_admin)
# 5
chamar(5, "Excluir um autor (sem livros vinculados)", "DELETE", f"/autores/{aid + 1}", 200, token=tk_admin)
# 16
chamar(16, "Tentar consultar um registro inexistente", "GET", "/autores/9999", 404, token=tk_user)

# ---- Casos de erro adicionais ----
chamar("E1", "Livro com autor inexistente", "POST", "/livros", 404,
       {"titulo": "Sem autor", "ano": 2000, "autor_id": 9999}, tk_admin)
chamar("E2", "Autor sem o campo obrigatório 'nome'", "POST", "/autores", 400,
       {"nacionalidade": "Brasileira"}, tk_admin)
chamar("E3", "Excluir autor que possui livros (409)", "DELETE", f"/autores/{aid}", 409, token=tk_admin)
chamar("E4", "Login com senha incorreta", "POST", "/login", 401,
       {"email": "maria@email.com", "senha": "errada"})
chamar("E5", "Cadastro com e-mail duplicado", "POST", "/cadastro", 409,
       {"nome": "Maria 2", "email": "maria@email.com", "senha": "senha123"})
chamar("E6", "Token inválido", "GET", "/perfil", 401, token="token.invalido.aqui")
chamar("E7", "Usuário comum tentando excluir autor (403)", "DELETE", f"/autores/{aid}", 403, token=tk_user)
chamar("E8", "Autoescalada de perfil: cadastro público pedindo 'administrador' (403)", "POST", "/cadastro", 403,
       {"nome": "Intruso", "email": "intruso@email.com", "senha": "senha123", "perfil": "administrador"})
chamar("E9", "Atualizar livro inexistente", "PUT", "/livros/9999", 404,
       {"titulo": "X", "ano": 2000, "autor_id": aid}, tk_admin)
chamar("E10", "Rota inexistente (404 em JSON)", "GET", "/rota-que-nao-existe", 404)

total, passou = len(resultados), sum(resultados)
cabecalho = (
    "# Evidências dos testes - API Biblioteca\n\n"
    "Autor: Lucas Queiroz Costa\n\n"
    f"**Resumo:** {passou}/{total} cenários passaram.\n\n"
    "Gerado automaticamente por `testes/executar_testes.py` (cliente de testes do Flask, "
    "banco SQLite temporário). Os números dos testes seguem a lista do enunciado (1 a 16); "
    "prefixos `prep`, `b` e `E` são passos de apoio e casos de erro extras.\n\n---\n\n"
)
os.makedirs(os.path.join(RAIZ, "evidencias"), exist_ok=True)
with open(os.path.join(RAIZ, "evidencias", "evidencias_testes.md"), "w", encoding="utf-8") as f:
    f.write(cabecalho + "\n".join(linhas))

os.remove(DB_TESTE)
print(f"{passou}/{total} cenários passaram")
sys.exit(0 if passou == total else 1)
