from fastapi import  UploadFile, File, APIRouter
from database import get_connection
from models import HonorarioBase, ClienteBase, ContactoBase
import pandas as pd
import io
import numpy as np



router = APIRouter()

#Endpoint para obtener todos los honorarios
@router.get("/honorarios")
def read_honorarios():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM honorarios")
    honorarios = cursor.fetchall()
    cursor.close()
    conn.close()
    return honorarios

# Endpoint IMPORTAR HONORARIOS desde Excel
@router.post("/honorarios/importar")
async def importar_honorarios(file: UploadFile = File(...)):
    # Leer el archivo Excel subido con IoBytesIO para manejarlo en memoria
    contents = await file.read()
    df = pd.read_excel(io.BytesIO(contents), header=None)
    print(df.head(15))  # Verificar que el DataFrame se ha leído correctamente

    # Normalizar los datos usando la función del módulo normalize.py
    from normalize import normalizar_informe
    honorarios_normalizados = normalizar_informe(df)
    # Insertar los datos normalizados en la base de datos
    conn = get_connection()
    cursor = conn.cursor()
    insertados = 0
    duplicados = 0
    for honorario in honorarios_normalizados.to_dict(orient="records"):

        honorario = {k: (None if pd.isna(v) else v) for k, v in honorario.items()}

        cursor.execute("""
            INSERT IGNORE INTO clientes (cuenta_cliente,nombre)
            VALUES (%s, %s)
        """, (
            honorario.get("cuenta_cliente"),
            honorario.get("nombre_cliente")
        ))

        cursor.execute("""
            INSERT IGNORE INTO honorarios (id, asiento, cuenta_cliente, factura, descripcion, fecha_asiento, fecha_vencimiento, importe, saldo, estado, cups, instalacion_id, created_at, created_by, tipo)
            VALUES (NULL, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NULL, NOW(), 'admin', %s)
        """, (
            honorario.get("asiento"),
            honorario.get("cuenta_cliente"),
            honorario.get("factura"),
            honorario.get("descripcion"),
            honorario.get("fecha_asiento"),
            honorario.get("fecha_vencimiento"),
            honorario.get("importe"),
            honorario.get("saldo"),
            honorario.get("estado"),
            honorario.get("cups"),
            honorario.get("tipo_transaccion")
        ))
        if cursor.rowcount == 1:
            insertados += 1
        else:
            duplicados += 1
    conn.commit()
    cursor.close()
    conn.close()
    return {
        "message": "Importación completada",
        "insertados": insertados,
        "duplicados_omitidos": duplicados,
        "total_procesados": insertados + duplicados
    }