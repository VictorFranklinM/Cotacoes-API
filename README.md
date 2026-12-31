# API de Cotações

API REST com autenticação que consulta a [AwesomeAPI](https://docs.awesomeapi.com.br/api-de-moedas)
e salva conversões de moedas por usuário.

## Como rodar com Docker

Requer o Docker Desktop.

```powershell
Copy-Item .env.example .env   # depois preencha POSTGRES_PASSWORD e JWT_SECRET
docker compose up -d --build
docker compose ps
```

Para parar: `docker compose down`.

## Como rodar em desenvolvimento (Windows / PowerShell)

Requer Python 3.12 ou superior.

```powershell
cd backend
python.exe -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
docker compose up -d db redis
.venv\Scripts\python -m alembic upgrade head
.venv\Scripts\python -m uvicorn app.main:app --reload
```

Documentação interativa: http://localhost:8000/docs
