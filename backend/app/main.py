from fastapi import FastAPI

app = FastAPI(title="Security SaaS API")

@app.get("/health")
def health():
    return {"status": "ok"}
