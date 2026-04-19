from database import get_connection
from models import InstalacionBase
from fastapi import APIRouter, HTTPException


router = APIRouter()


#Endpoints para listar, agregar, editar y eliminar instalaciones

@router.get("/instalaciones")
def listar_instalaciones():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM instalaciones")
    instalaciones = cursor.fetchall()
    cursor.close()
    conn.close()
    return instalaciones

@router.get("/instalaciones/{cups}")
def obtener_instalacion(cups: str):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM instalaciones WHERE cups = %s", (cups,))
    instalacion = cursor.fetchone()
    cursor.close()
    conn.close()
    if not instalacion:
        raise HTTPException(status_code=404, detail="Instalación no encontrada")
    return instalacion

@router.post("/instalaciones")
def agregar_instalacion(instalacion: InstalacionBase):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO instalaciones (cups, cliente_id, nombre, activo, observaciones) VALUES (%s, %s, %s, %s, %s)", 
                   (instalacion.cups, instalacion.cliente_id, instalacion.nombre, instalacion.activo, instalacion.observaciones))
    conn.commit()
    cursor.close()
    conn.close()
    return {"message": "Instalación agregada correctamente"}