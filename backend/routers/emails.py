from fastapi import APIRouter, HTTPException
from database import get_connection
from groq import Groq
from typing import Any
import os
from dotenv import load_dotenv

load_dotenv()

router = APIRouter()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))


@router.get("/cobros-sin-liquidar/{cuenta_cliente}")
def get_cobros_sin_liquidar(cuenta_cliente: str):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        "SELECT * FROM honorarios WHERE cuenta_cliente = %s AND estado = 'Cobro Sin Liquidar'",
        (cuenta_cliente,)
    )
    cobros = cursor.fetchall()
    cursor.close()
    connection.close()
    return cobros


@router.post("/emails/cobros-sin-liquidar/{cuenta_cliente}")
def generate_email(cuenta_cliente: str):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM honorarios WHERE cuenta_cliente = %s AND estado = 'Cobro Sin Liquidar'",
        (cuenta_cliente,)
    )
    cobros_sin_liquidar: list[Any] = cursor.fetchall()

    cursor.close()
    connection.close()

    if not cobros_sin_liquidar:
        raise HTTPException(status_code=404, detail="No se encontraron cobros sin liquidar para esta cuenta cliente")

    conn2 = get_connection()
    cursor2 = conn2.cursor(dictionary=True)
    cursor2.execute(
        """
        SELECT co.nombre, co.email
        FROM contactos co
        JOIN clientes cl ON co.cliente_id = cl.id
        WHERE cl.cuenta_cliente = %s AND co.principal = 1
        LIMIT 1
        """,
        (cuenta_cliente,)
    )
    contacto_principal: Any = cursor2.fetchone()
    cursor2.close()
    conn2.close()

    if not contacto_principal:
        raise HTTPException(status_code=404, detail="No se encontró un contacto principal para esta cuenta cliente")

    system_prompt = """Eres el departamento de administración de una empresa de representación energética.
Redacta un email muy breve y directo en español de España preguntando a qué facturas corresponden unos cobros recibidos.

Si hay UN solo cobro, usa este formato:
Buenas tardes,

En fecha [fecha] hemos recibido un cobro por importe de [importe]€ en el que se refleja la siguiente descripción [descripcion], ¿podrían indicarnos a qué factura/facturas se corresponde?

Muchas gracias

Saludos,
Departamento de Administración

Si hay VARIOS cobros, usa este formato:
Buenas tardes,

Hemos recibido los siguientes cobros en los que se refleja la descripción indicada:

- Fecha: [fecha] | Importe: [importe]€ | Descripción: [descripción]
- Fecha: [fecha] | Importe: [importe]€ | Descripción: [descripción]

¿Podrían indicarnos a qué factura o facturas corresponde cada uno de ellos?

Muchas gracias

Saludos,
Departamento de Administración

No añadas más texto, presentaciones ni despedidas elaboradas."""

    cobros_texto = "\n".join([
        f"- Fecha: {c['fecha_asiento']} | Importe: {abs(c['importe'])}€ | Descripción: {c['descripcion'] or 'Sin descripción'}"
        for c in cobros_sin_liquidar
    ])

    user_prompt = f"""Genera el email para estos cobros:
{cobros_texto}"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
    )

    return {
        "destinatario": contacto_principal["email"],
        "nombre_contacto": contacto_principal["nombre"],
        "borrador": response.choices[0].message.content,
    }
