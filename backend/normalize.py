# normalizar.py - Procesamiento del informe de transacciones abiertas del ERP
#
# El Excel del ERP tiene estructura vertical:
# - Cada cliente tiene una cabecera con su cuenta y nombre
# - Seguida de los encabezados de columna
# - Seguida de sus transacciones
# - Luego el siguiente cliente
#
# Este módulo convierte esa estructura en un DataFrame plano:
# una fila por transacción con el cliente asociado
#
# Columnas resultantes:
# cuenta_cliente, nombre_cliente, fecha_factura, asiento,
# factura, descripcion, fecha_vencimiento, importe, saldo
#
# Reglas de negocio:
# - Importe positivo → factura pendiente
# - Importe negativo → cobro sin liquidar

import pandas as pd


# método para determinar la tipología de un honorario según el importe y la fecha de vencimiento
def estado_honorario(importe, fecha_vencimiento,tipo_transaccion):
    hoy = pd.Timestamp.today().normalize()
    if pd.isna(importe) or pd.isna(fecha_vencimiento):
        return "Desconocida"        
    fecha_vencimiento = pd.to_datetime(fecha_vencimiento).normalize()
    if importe > 0 and fecha_vencimiento < hoy:
        return "Vencido"
    elif importe > 0 and fecha_vencimiento >= hoy:
        return "Pendiente"
    elif importe < 0 and tipo_transaccion in ["Cobro", "Cobro antiguo"]:
        return "Cobro Sin Liquidar"
    else:
        return "Revisar"

def tipo_transaccion(asiento):
    if pd.isna(asiento):
        return "Desconocida"
    
    asiento_str = str(asiento).lower()
    if "amereh" in asiento_str:
        return "Factura de Honorarios"
    elif "amexco" in asiento_str:
        return "Cobro"
    elif "amedgn" in asiento_str:
        return "Diario General/Traspaso"
    elif "amefs" in asiento_str:
        return "Factura de servicios"
    elif "arxco" in asiento_str:
        return "Cobro antiguo"
    else:
        return "Saldo antiguo"
   

def normalizar_informe(source):

   
    if isinstance(source, str):
        df = pd.read_excel(source, header=None)
    else:
        df = source  # ya es un DataFrame

   
    # Variables para almacenar el cliente actual
    cuenta_cliente = None
    nombre_cliente = None
    transacciones = []


    skip_next = False  # Variable para saltar la fila de encabezados de columnas

        # Recorrer cada fila del DataFrame
    for index, row in df.iterrows():
        # Si la fila tiene datos en la primera columna y empieza con "AMEC", es una cabecera de cliente
        if pd.notna(row[0]) and str(row[0]).startswith("AMEC"):
            cuenta_cliente = row[0]
            nombre_cliente = row[2] if pd.notna(row[2]) else None
            skip_next = True  # La siguiente fila es de encabezados, la saltamos
        # Si la fila es la de encabezados de columnas, la saltamos
        elif skip_next:
            skip_next = False
            continue
          
        
        # El siguiente bloque se asegura de que solo procesamos filas de transacciones si ya hemos identificado un cliente (cuenta_cliente no es None).
        elif pd.notna(row[1]) and cuenta_cliente is not None:
            # Construir un diccionario con los datos de la transacción, aplicando las reglas de negocio para determinar el estado del honorario y su tipología.
            tipo = tipo_transaccion(row[1] if pd.notna(row[1]) else None)
            transaccion = {
                "cuenta_cliente": cuenta_cliente,
                "nombre_cliente": nombre_cliente,
                "fecha_factura": pd.to_datetime(row[0]).normalize() if pd.notna(row[0]) else None,
                "asiento": row[1] if pd.notna(row[1]) else None,
                "factura": row[2] if pd.notna(row[2]) else None,
                "descripcion": row[4] if pd.notna(row[4]) else None,
                "fecha_vencimiento": pd.to_datetime(row[5]).normalize() if pd.notna(row[5]) else None,
                "importe": row[7] if pd.notna(row[7]) else None,
                "saldo": row[8] if pd.notna(row[8]) else None,
                "estado": estado_honorario(row[7], row[5], tipo),
                "tipo_transaccion": tipo
            }
            # Agregar la transacción a la lista de transacciones
            transacciones.append(transaccion)

    # Convertir la lista de transacciones en un DataFrame
    df_result = pd.DataFrame(transacciones)

    # Convertir columnas de fecha a tipo date (sin hora)
    for col in ["fecha_factura", "fecha_vencimiento"]:
        df_result[col] = pd.to_datetime(df_result[col]).dt.date

    return df_result

# Ejemplo de uso
# Archivo a normalizar en ruta de entrada C:\Users\brand\Desktop\proyecto python\honorarios_re\data\raw
if __name__ == "__main__":
    df_normalizado = normalizar_informe("C:\\Users\\brand\\Desktop\\proyecto python\\honorarios_re\\data\\raw\\informe_erp.xlsx")
    print(df_normalizado.head())
# Almacenar el DataFrame normalizado en un nuevo Excel en ruta de salida C:\Users\brand\Desktop\proyecto python\honorarios_re\data\output
    df_normalizado.to_excel("C:\\Users\\brand\\Desktop\\proyecto python\\honorarios_re\\data\\output\\informe_normalizado.xlsx", index=False)

# Este módulo se puede ejecutar de forma independiente para probar la normalización.
# Luego se integrará en el backend para procesar los archivos subidos por el usuario.


