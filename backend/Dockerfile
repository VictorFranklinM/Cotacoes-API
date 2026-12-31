FROM python:3.13-slim

WORKDIR /app

# Dependências primeiro: o Docker reaproveita esta camada enquanto o arquivo não mudar
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

# Roda sem privilégios de administrador
RUN useradd --create-home appuser
USER appuser

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
