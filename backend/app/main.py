from fastapi import FastAPI

app = FastAPI(
    title="API de Cotações",
    description="Salva conversões de moedas com a cotação do momento.",
    version="0.1.0",
)


@app.get("/health", tags=["Status"], summary="Verifica se a API está no ar")
def health() -> dict[str, str]:
    return {"status": "ok"}
