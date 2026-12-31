# API de Cotações

API REST com autenticação que converte valores entre moedas usando a cotação do momento e salva
o histórico de cada usuário.

**Tecnologias:** Python, FastAPI, PostgreSQL, SQLAlchemy, Alembic, Redis, Docker, JWT e bcrypt.

## API pública escolhida

[AwesomeAPI de cotações](https://docs.awesomeapi.com.br/api-de-moedas):

- não exige chave para o uso básico, então o projeto roda sem cadastro externo.
- oferece cotações de moedas em tempo quase real, um dado que faz sentido salvar com data e hora.
- permite uma regra de negócio simples sobre o dado externo: a conversão de valores.

Sem chave, a AwesomeAPI guarda as respostas em cache por 1 minuto e pode limitar as chamadas (erro 429). O cache no Redis reduz o número de consultas.

## Como rodar do zero

### Com Docker (recomendado)

Requisitos: [Git](https://git-scm.com/) e Docker com o plugin Compose
([Docker Desktop](https://docs.docker.com/desktop/) no Windows e macOS,
[Docker Engine](https://docs.docker.com/engine/install/ubuntu/) no Linux).
No Linux, se o Docker pedir permissão, use `sudo` antes dos comandos `docker`.

```bash
git clone https://github.com/VictorFranklinM/Cotacoes-API.git
cd cotacoes-api
cp .env.example .env        # no PowerShell: Copy-Item .env.example .env
```

Preencha no `.env` as variáveis `POSTGRES_PASSWORD` e `JWT_SECRET`. Para gerar o secret:

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"   # no Windows: python.exe -c ...
```

Suba a API, o banco e o Redis:

```bash
docker compose up -d --build
```

As tabelas são criadas automaticamente. Documentação interativa: <http://localhost:8000/docs>.
Para parar: `docker compose down`.

### Desenvolvimento local

Requer também Python 3.12 ou superior. Crie o `.env` antes e, se o contêiner `api` estiver
ligado, pare-o com `docker compose stop api`.

Linux e macOS (no Ubuntu, instale antes o pacote `python3-venv`):

```bash
docker compose up -d db redis
cd backend
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m alembic upgrade head
.venv/bin/python -m uvicorn app.main:app --reload
```

Windows (PowerShell):

```powershell
docker compose up -d db redis
cd backend
python.exe -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m alembic upgrade head
.venv\Scripts\python -m uvicorn app.main:app --reload
```

### Variáveis de ambiente

| Variável | Obrigatória | Padrão | Descrição |
|---|---|---|---|
| `POSTGRES_USER` | sim | `cotacoes` no exemplo | Usuário do banco |
| `POSTGRES_PASSWORD` | sim | | Senha do banco |
| `POSTGRES_DB` | sim | `cotacoes` no exemplo | Nome do banco |
| `POSTGRES_PORT` | não | `5433` | Porta do banco no seu computador |
| `REDIS_PORT` | não | `6379` | Porta do Redis no seu computador |
| `API_PORT` | não | `8000` | Porta da API no Docker |
| `JWT_SECRET` | sim | | Secret com pelo menos 32 caracteres |
| `JWT_EXPIRE_MINUTES` | não | `60` | Validade do token |

## Endpoints

| Método | Rota | Token | Descrição |
|---|---|---|---|
| POST | `/auth/register` | não | Cria um usuário |
| POST | `/auth/login` | não | Devolve um token JWT |
| GET | `/users/me` | sim | Dados do usuário autenticado |
| GET | `/rates/{pair}` | sim | Cotação atual, por exemplo `USD-BRL` |
| POST | `/conversions` | sim | Converte um valor e salva |
| GET | `/conversions?page=1&limit=10` | sim | Lista as suas conversões |

## Exemplos de chamadas

Os exemplos usam bash (no Windows, use o Git Bash). Também dá para testar tudo pelo `/docs`.

```bash
# Cadastro
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "joanna@gmail.com", "password": "senha123"}'

# Login: copie o access_token da resposta
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "joanna@gmail.com", "password": "senha123"}'

TOKEN="cole-o-token-aqui"

# Usuário autenticado
curl http://localhost:8000/users/me -H "Authorization: Bearer $TOKEN"

# Cotação
curl http://localhost:8000/rates/USD-BRL -H "Authorization: Bearer $TOKEN"

# Nova conversão
curl -X POST http://localhost:8000/conversions \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"from_currency": "USD", "to_currency": "BRL", "amount": "10.99"}'

# Conversões salvas
curl "http://localhost:8000/conversions?page=1&limit=10" -H "Authorization: Bearer $TOKEN"
```

### Erros

Todos seguem o formato `{"error": "mensagem"}`.

| Código | Quando acontece |
|---|---|
| 401 | Token ausente, inválido ou expirado; e-mail ou senha incorretos |
| 404 | Par de moedas não encontrado |
| 409 | E-mail já cadastrado |
| 422 | Dados inválidos |
| 500 | Erro inesperado ou falha na AwesomeAPI |

## Testes e lint

Dentro de `backend`, com o ambiente virtual criado. No Linux e macOS:

```bash
.venv/bin/python -m pytest
.venv/bin/python -m ruff check .
.venv/bin/python -m ruff format --check .
```

No Windows, troque `.venv/bin/python` por `.venv\Scripts\python`.

Os testes usam mocks e não precisam de banco, Redis ou internet.

## Organização do código

```
backend/
  app/
    routes/         # HTTP: recebe a requisição e define o código de resposta
    services/       # regras de negócio
    repositories/   # acesso ao banco
    clients/        # comunicação com a AwesomeAPI
    schemas/        # validação de entrada e formato de saída
    models/         # tabelas
    core/           # configuração, segurança, cache e erros
  alembic/          # migrações do banco
  tests/
```

## Decisões

- **E-mail e senha só com ASCII visível:** senha de 8 a 72 caracteres, o limite do bcrypt.
- **Dinheiro com `Decimal`:** `amount` e `result` têm 2 casas; a cotação mantém a precisão original.
- **Cotação gravada na conversão:** o histórico não muda quando o câmbio muda.
- **Cache de 60 segundos:** se o Redis falhar, a API continua funcionando sem cache.
- **Horários:** guardados com fuso no banco e devolvidos no horário de Brasília.