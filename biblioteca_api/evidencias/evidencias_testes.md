# Evidências dos testes - API Biblioteca

Autor: Lucas Queiroz Costa

**Resumo:** 30/30 cenários passaram.

Gerado automaticamente por `testes/executar_testes.py` (cliente de testes do Flask, banco SQLite temporário). Os números dos testes seguem a lista do enunciado (1 a 16); prefixos `prep`, `b` e `E` são passos de apoio e casos de erro extras.

---

### Teste prep-1 - Login do administrador (semeado)

- **Requisição:** `POST /login` (sem token)
- **Corpo enviado:** `{"email": "admin@biblioteca.com", "senha": "admin123"}`
- **Status esperado:** 200 | **Status obtido:** 200 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
{
  "mensagem": "Login realizado com sucesso.",
  "token": "eyJhbGciOiJIUzI1NiIsInR5c...(truncado)",
  "tipo": "Bearer",
  "perfil": "administrador"
}
```

### Teste 10 - Cadastrar um usuário

- **Requisição:** `POST /cadastro` (sem token)
- **Corpo enviado:** `{"nome": "Maria Leitora", "email": "maria@email.com", "senha": "senha123"}`
- **Status esperado:** 201 | **Status obtido:** 201 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
{
  "mensagem": "Usuário cadastrado com sucesso.",
  "usuario": {
    "id": 2,
    "nome": "Maria Leitora",
    "email": "maria@email.com",
    "perfil": "usuario"
  }
}
```

### Teste 11 - Realizar login e obter o JWT

- **Requisição:** `POST /login` (sem token)
- **Corpo enviado:** `{"email": "maria@email.com", "senha": "senha123"}`
- **Status esperado:** 200 | **Status obtido:** 200 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
{
  "mensagem": "Login realizado com sucesso.",
  "token": "eyJhbGciOiJIUzI1NiIsInR5c...(truncado)",
  "tipo": "Bearer",
  "perfil": "usuario"
}
```

### Teste 12 - Acessar /perfil com token válido

- **Requisição:** `GET /perfil` (com token)
- **Status esperado:** 200 | **Status obtido:** 200 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
{
  "id": 2,
  "nome": "Maria Leitora",
  "email": "maria@email.com",
  "perfil": "usuario"
}
```

### Teste 13 - Tentar acessar /perfil sem token

- **Requisição:** `GET /perfil` (sem token)
- **Status esperado:** 401 | **Status obtido:** 401 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
{
  "erro": "Não autenticado",
  "mensagem": "Token ausente. Envie 'Authorization: Bearer <token>'."
}
```

### Teste 1 - Cadastrar um autor

- **Requisição:** `POST /autores` (com token)
- **Corpo enviado:** `{"nome": "Machado de Assis", "nacionalidade": "Brasileira"}`
- **Status esperado:** 201 | **Status obtido:** 201 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
{
  "id": 1,
  "nome": "Machado de Assis",
  "nacionalidade": "Brasileira"
}
```

### Teste 1b - Cadastrar segundo autor (para o teste de exclusão)

- **Requisição:** `POST /autores` (com token)
- **Corpo enviado:** `{"nome": "Autor Temporário", "nacionalidade": "Portuguesa"}`
- **Status esperado:** 201 | **Status obtido:** 201 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
{
  "id": 2,
  "nome": "Autor Temporário",
  "nacionalidade": "Portuguesa"
}
```

### Teste 2 - Consultar todos os autores

- **Requisição:** `GET /autores` (com token)
- **Status esperado:** 200 | **Status obtido:** 200 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
[
  {
    "id": 1,
    "nome": "Machado de Assis",
    "nacionalidade": "Brasileira"
  },
  {
    "id": 2,
    "nome": "Autor Temporário",
    "nacionalidade": "Portuguesa"
  }
]
```

### Teste 3 - Consultar um autor pelo identificador

- **Requisição:** `GET /autores/1` (com token)
- **Status esperado:** 200 | **Status obtido:** 200 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
{
  "id": 1,
  "nome": "Machado de Assis",
  "nacionalidade": "Brasileira"
}
```

### Teste 4 - Atualizar um autor

- **Requisição:** `PUT /autores/1` (com token)
- **Corpo enviado:** `{"nome": "Joaquim Maria Machado de Assis", "nacionalidade": "Brasileira"}`
- **Status esperado:** 200 | **Status obtido:** 200 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
{
  "id": 1,
  "nome": "Joaquim Maria Machado de Assis",
  "nacionalidade": "Brasileira"
}
```

### Teste 14 - Tentar cadastrar um livro como usuário comum (403)

- **Requisição:** `POST /livros` (com token)
- **Corpo enviado:** `{"titulo": "Dom Casmurro", "ano": 1899, "autor_id": 1}`
- **Status esperado:** 403 | **Status obtido:** 403 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
{
  "erro": "Acesso negado",
  "mensagem": "Apenas administradores podem executar esta operação."
}
```

### Teste 15 - Cadastrar um livro como administrador

- **Requisição:** `POST /livros` (com token)
- **Corpo enviado:** `{"titulo": "Dom Casmurro", "ano": 1899, "autor_id": 1}`
- **Status esperado:** 201 | **Status obtido:** 201 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
{
  "id": 1,
  "titulo": "Dom Casmurro",
  "ano": 1899,
  "autor": {
    "id": 1,
    "nome": "Joaquim Maria Machado de Assis",
    "nacionalidade": "Brasileira"
  }
}
```

### Teste 6 - Cadastrar um livro relacionado a um autor (2º livro)

- **Requisição:** `POST /livros` (com token)
- **Corpo enviado:** `{"titulo": "Memórias Póstumas de Brás Cubas", "ano": 1881, "autor_id": 1}`
- **Status esperado:** 201 | **Status obtido:** 201 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
{
  "id": 2,
  "titulo": "Memórias Póstumas de Brás Cubas",
  "ano": 1881,
  "autor": {
    "id": 1,
    "nome": "Joaquim Maria Machado de Assis",
    "nacionalidade": "Brasileira"
  }
}
```

### Teste 6b - Cadastrar livro temporário (para o teste de exclusão)

- **Requisição:** `POST /livros` (com token)
- **Corpo enviado:** `{"titulo": "Livro Temporário", "ano": 2000, "autor_id": 1}`
- **Status esperado:** 201 | **Status obtido:** 201 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
{
  "id": 3,
  "titulo": "Livro Temporário",
  "ano": 2000,
  "autor": {
    "id": 1,
    "nome": "Joaquim Maria Machado de Assis",
    "nacionalidade": "Brasileira"
  }
}
```

### Teste 7 - Consultar livros com informações dos autores (JOIN)

- **Requisição:** `GET /livros` (com token)
- **Status esperado:** 200 | **Status obtido:** 200 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
[
  {
    "id": 1,
    "titulo": "Dom Casmurro",
    "ano": 1899,
    "autor": {
      "id": 1,
      "nome": "Joaquim Maria Machado de Assis",
      "nacionalidade": "Brasileira"
    }
  },
  {
    "id": 2,
    "titulo": "Memórias Póstumas de Brás Cubas",
    "ano": 1881,
    "autor": {
      "id": 1,
      "nome": "Joaquim Maria Machado de Assis",
      "nacionalidade": "Brasileira"
    }
  },
  {
    "id": 3,
    "titulo": "Livro Temporário",
    "ano": 2000,
    "autor": {
      "id": 1,
      "nome": "Joaquim Maria Machado de Assis",
      "nacionalidade": "Brasileira"
    }
  }
]
```

### Teste 7b - Consultar um livro específico com dados do autor

- **Requisição:** `GET /livros/1` (com token)
- **Status esperado:** 200 | **Status obtido:** 200 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
{
  "id": 1,
  "titulo": "Dom Casmurro",
  "ano": 1899,
  "autor": {
    "id": 1,
    "nome": "Joaquim Maria Machado de Assis",
    "nacionalidade": "Brasileira"
  }
}
```

### Teste 8 - Atualizar um livro

- **Requisição:** `PUT /livros/1` (com token)
- **Corpo enviado:** `{"titulo": "Dom Casmurro (edição revisada)", "ano": 1900, "autor_id": 1}`
- **Status esperado:** 200 | **Status obtido:** 200 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
{
  "id": 1,
  "titulo": "Dom Casmurro (edição revisada)",
  "ano": 1900,
  "autor": {
    "id": 1,
    "nome": "Joaquim Maria Machado de Assis",
    "nacionalidade": "Brasileira"
  }
}
```

### Teste 9 - Excluir um livro

- **Requisição:** `DELETE /livros/3` (com token)
- **Status esperado:** 200 | **Status obtido:** 200 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
{
  "mensagem": "Livro 3 excluído com sucesso."
}
```

### Teste 5 - Excluir um autor (sem livros vinculados)

- **Requisição:** `DELETE /autores/2` (com token)
- **Status esperado:** 200 | **Status obtido:** 200 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
{
  "mensagem": "Autor 2 excluído com sucesso."
}
```

### Teste 16 - Tentar consultar um registro inexistente

- **Requisição:** `GET /autores/9999` (com token)
- **Status esperado:** 404 | **Status obtido:** 404 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
{
  "erro": "Não encontrado",
  "mensagem": "Autor 9999 não encontrado."
}
```

### Teste E1 - Livro com autor inexistente

- **Requisição:** `POST /livros` (com token)
- **Corpo enviado:** `{"titulo": "Sem autor", "ano": 2000, "autor_id": 9999}`
- **Status esperado:** 404 | **Status obtido:** 404 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
{
  "erro": "Não encontrado",
  "mensagem": "Autor 9999 não existe."
}
```

### Teste E2 - Autor sem o campo obrigatório 'nome'

- **Requisição:** `POST /autores` (com token)
- **Corpo enviado:** `{"nacionalidade": "Brasileira"}`
- **Status esperado:** 400 | **Status obtido:** 400 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
{
  "erro": "Dados inválidos",
  "mensagem": "O campo 'nome' é obrigatório."
}
```

### Teste E3 - Excluir autor que possui livros (409)

- **Requisição:** `DELETE /autores/1` (com token)
- **Status esperado:** 409 | **Status obtido:** 409 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
{
  "erro": "Conflito",
  "mensagem": "Autor possui 2 livro(s) cadastrado(s). Exclua os livros antes."
}
```

### Teste E4 - Login com senha incorreta

- **Requisição:** `POST /login` (sem token)
- **Corpo enviado:** `{"email": "maria@email.com", "senha": "errada"}`
- **Status esperado:** 401 | **Status obtido:** 401 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
{
  "erro": "Não autenticado",
  "mensagem": "E-mail ou senha incorretos."
}
```

### Teste E5 - Cadastro com e-mail duplicado

- **Requisição:** `POST /cadastro` (sem token)
- **Corpo enviado:** `{"nome": "Maria 2", "email": "maria@email.com", "senha": "senha123"}`
- **Status esperado:** 409 | **Status obtido:** 409 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
{
  "erro": "Conflito",
  "mensagem": "E-mail já cadastrado."
}
```

### Teste E6 - Token inválido

- **Requisição:** `GET /perfil` (com token)
- **Status esperado:** 401 | **Status obtido:** 401 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
{
  "erro": "Não autenticado",
  "mensagem": "Token inválido."
}
```

### Teste E7 - Usuário comum tentando excluir autor (403)

- **Requisição:** `DELETE /autores/1` (com token)
- **Status esperado:** 403 | **Status obtido:** 403 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
{
  "erro": "Acesso negado",
  "mensagem": "Apenas administradores podem executar esta operação."
}
```

### Teste E8 - Autoescalada de perfil: cadastro público pedindo 'administrador' (403)

- **Requisição:** `POST /cadastro` (sem token)
- **Corpo enviado:** `{"nome": "Intruso", "email": "intruso@email.com", "senha": "senha123", "perfil": "administrador"}`
- **Status esperado:** 403 | **Status obtido:** 403 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
{
  "erro": "Acesso negado",
  "mensagem": "Apenas um administrador autenticado pode criar outro administrador."
}
```

### Teste E9 - Atualizar livro inexistente

- **Requisição:** `PUT /livros/9999` (com token)
- **Corpo enviado:** `{"titulo": "X", "ano": 2000, "autor_id": 1}`
- **Status esperado:** 404 | **Status obtido:** 404 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
{
  "erro": "Não encontrado",
  "mensagem": "Livro 9999 não encontrado."
}
```

### Teste E10 - Rota inexistente (404 em JSON)

- **Requisição:** `GET /rota-que-nao-existe` (sem token)
- **Status esperado:** 404 | **Status obtido:** 404 | **Resultado:** PASSOU ✅
- **Resposta:**

```json
{
  "erro": "Not Found",
  "mensagem": "The requested URL was not found on the server. If you entered the URL manually please check your spelling and try again."
}
```
