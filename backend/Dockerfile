FROM python:3.13-slim

WORKDIR /app

# Dependências primeiro: o Docker reaproveita esta camada enquanto o arquivo não mudar
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY alembic ./alembic
COPY alembic.ini .

# Roda sem privilégios de administrador
RUN useradd --create-home appuser
USER appuser

EXPOSE 8000
# Aplica as migrações pendentes e depois sobe a API
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port 8000"]
