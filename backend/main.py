from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import honorarios
from routers import clientes
from routers import contactos
from routers import dashboard
from routers import instalaciones
from routers import emails


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

#Router para honorarios
app.include_router(honorarios.router)

@app.get("/")
def root():
    return {"status": "ok", "app": "regen-fees-manager"}


#Router para clientes
app.include_router(clientes.router)

#Router para contactos
app.include_router(contactos.router)

#Router para dashboard
app.include_router(dashboard.router)

#Router para instalaciones
app.include_router(instalaciones.router)

#Router para emails
app.include_router(emails.router)