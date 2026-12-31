# API de Cotações

API REST com autenticação que consulta a [AwesomeAPI](https://docs.awesomeapi.com.br/api-de-moedas)
e salva conversões de moedas por usuário.

## Como rodar (Windows / PowerShell)

Requer Python 3.12 ou superior.

```powershell
cd backend
python.exe -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m uvicorn app.main:app --reload
```

Documentação interativa: http://localhost:8000/docs
