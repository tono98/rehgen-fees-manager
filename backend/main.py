from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import honorarios
from routers import clientes

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(honorarios.router)

@app.get("/")
def root():
    return {"status": "ok", "app": "regen-fees-manager"}

app.include_router(clientes.router)