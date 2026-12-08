# API REST - Biblioteca

**Autor:** Lucas Queiroz Costa

API REST para gerenciamento de uma biblioteca (autores, livros e usuários), feita com **Python, Flask e SQLite**, com autenticação **JWT**, controle de acesso por perfil, Blueprints e tratamento padronizado de erros.

## Estrutura

```
biblioteca_api/
├── app.py            # cria o app, registra Blueprints e handlers globais de erro
├── database.py       # conexão SQLite, criação das tabelas e admin inicial
├── biblioteca.db     # banco SQLite (criado automaticamente se não existir)
├── requirements.txt
├── README.md
├── routes/
│   ├── __init__.py
│   ├── auth.py       # /cadastro, /login, /perfil + decoradores JWT (token_required, admin_required)
│   ├── autores.py    # CRUD de autores
│   └── livros.py     # CRUD de livros (com INNER JOIN em autores)
├── testes/
│   └── executar_testes.py   # roda os 16 cenários + casos de erro extras
└── evidencias/
    └── evidencias_testes.md # resultado dos testes (30/30 passaram)
```

## Instalação e execução

Requer Python 3.10+.

```bash
git clone <URL_DO_REPOSITORIO>
cd biblioteca_api

python -m venv venv
# Windows:  venv\Scripts\activate
# Linux/Mac: source venv/bin/activate

pip install -r requirements.txt
python app.py
```

A API sobe em `http://127.0.0.1:5000`. O banco e as tabelas são criados automaticamente.

**Variáveis de ambiente (opcionais):** `SECRET_KEY` (chave do JWT; defina uma própria em produção), `JWT_EXPIRACAO_MINUTOS` (padrão 60), `ADMIN_EMAIL` / `ADMIN_SENHA` (admin inicial).

### Administrador inicial

Na primeira execução é criado um administrador:

| E-mail | Senha |
|---|---|
| `admin@biblioteca.com` | `admin123` |

Cadastros feitos em `/cadastro` sempre nascem com perfil `usuario`. Para impedir escalada de privilégio, só um administrador autenticado consegue criar outro administrador (enviando `"perfil": "administrador"` junto com seu token).

## Autenticação

1. `POST /login` devolve o `token`.
2. Envie em todas as rotas protegidas: `Authorization: Bearer <token>`.
3. Senhas são armazenadas com `generate_password_hash()` e verificadas com `check_password_hash()`.

## Endpoints

| Método | Endpoint | Acesso | Descrição |
|---|---|---|---|
| POST | `/cadastro` | público | Cadastra usuário (`nome`, `email`, `senha`) |
| POST | `/login` | público | Retorna o JWT |
| GET | `/perfil` | autenticado | Dados do usuário autenticado |
| GET | `/autores` | autenticado | Lista autores |
| GET | `/autores/<id>` | autenticado | Consulta autor |
| POST | `/autores` | **administrador** | Cadastra autor (`nome` obrigatório, `nacionalidade` opcional) |
| PUT | `/autores/<id>` | **administrador** | Atualiza autor |
| DELETE | `/autores/<id>` | **administrador** | Exclui autor (409 se tiver livros) |
| GET | `/livros` | autenticado | Lista livros com dados do autor (JOIN) |
| GET | `/livros/<id>` | autenticado | Consulta livro com dados do autor |
| POST | `/livros` | **administrador** | Cadastra livro (`titulo`, `autor_id` obrigatórios; `ano` opcional) |
| PUT | `/livros/<id>` | **administrador** | Atualiza livro |
| DELETE | `/livros/<id>` | **administrador** | Exclui livro |

### Exemplo

```http
POST /livros
Authorization: Bearer <token_admin>
Content-Type: application/json

{"titulo": "Dom Casmurro", "ano": 1899, "autor_id": 1}
```
```json
{"id": 1, "titulo": "Dom Casmurro", "ano": 1899,
 "autor": {"id": 1, "nome": "Machado de Assis", "nacionalidade": "Brasileira"}}
```

## Códigos HTTP e erros

Todas as respostas são JSON. Erros seguem o formato `{"erro": "...", "mensagem": "..."}`.

| Código | Uso |
|---|---|
| 200 | Consulta/atualização/exclusão com sucesso |
| 201 | Registro criado |
| 400 | Corpo ausente/inválido ou campo obrigatório faltando |
| 401 | Token ausente, inválido ou expirado; login incorreto |
| 403 | Perfil sem permissão (usuário comum em rota de administrador) |
| 404 | Registro (ou autor referenciado) inexistente; rota inexistente |
| 405 | Método não permitido |
| 409 | Conflito (e-mail duplicado; autor com livros vinculados) |
| 500 | Erro interno |

## Testes

Os 16 cenários exigidos (sucesso e erro) estão automatizados:

```bash
python testes/executar_testes.py
```

O script usa um banco temporário e gera `evidencias/evidencias_testes.md`, com requisição, status esperado/obtido e resposta de cada teste. Resultado: **30/30 passaram** (16 obrigatórios + passos de apoio e casos de erro extras).

Os mesmos cenários podem ser reproduzidos manualmente no Postman ou Thunder Client seguindo a tabela de endpoints acima.
