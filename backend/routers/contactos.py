from fastapi import APIRouter
from database import get_connection
from models import ContactoBase



router = APIRouter()

#Endpoint para obtener todos los contactos con join con clientes
@router.get("/contactos")
def read_contactos():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT c.*, cl.nombre as cliente_nombre
        FROM contactos c
        JOIN clientes cl ON c.cliente_id = cl.id
    """)
    contactos = cursor.fetchall()
    cursor.close()
    conn.close()
    return contactos

#Endpoint para obtener contactos de un cliente específico por nombre de cuenta_cliente
@router.get("/contactos/buscar/{nombre_cliente}")
def read_contactos_cliente(nombre_cliente: str):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT co.*, cl.nombre, cl.cuenta_cliente 
        FROM contactos co
        JOIN clientes cl ON co.cliente_id = cl.id
        WHERE cl.nombre LIKE %s
    """, (f"%{nombre_cliente}%",))
    contactos = cursor.fetchall()
    cursor.close()
    conn.close()
    return contactos

#Endpoint para crear un nuevo contacto
@router.post("/contactos")
def create_contacto(contacto: ContactoBase):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO contactos (cliente_id, nombre, email, telefono, tipo, principal, instalacion_id)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (
        contacto.cliente_id,
        contacto.nombre,
        contacto.email,
        contacto.telefono,
        contacto.tipo,
        contacto.principal,
        contacto.instalacion_id
    ))
    conn.commit()
    cursor.close()
    conn.close()
    return {"message": "Contacto creado exitosamente"}