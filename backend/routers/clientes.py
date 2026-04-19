from database import get_connection
from fastapi import APIRouter


router = APIRouter()


#Endpoint para obtener la lista agrupada con total de honorarios por cliente
@router.get("/clientes/honorarios")
def read_clientes_honorarios():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT
	        cuenta_cliente,
            nombre,
            COUNT(*) as total_honorarios,
            SUM(CASE WHEN estado = 'Pendiente' THEN saldo else 0 END) as total_pendiente,
            SUM(CASE WHEN estado = 'Vencido' THEN saldo else 0 END) as total_vencido,
            SUM(CASE WHEN estado = 'Cobro Sin Liquidar' THEN saldo else 0 END) as cobros_sin_liquidar
        FROM honorarios_re.honorarios h
        JOIN honorarios_re.clientes c USING (cuenta_cliente)
        GROUP BY cuenta_Cliente, nombre;
    """)
    clientes_honorarios = cursor.fetchall()
    cursor.close()
    conn.close()
    return clientes_honorarios



#Endpoint para obtener todos los clientes
@router.get("/clientes")
def read_clientes():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM clientes")
    clientes = cursor.fetchall()
    cursor.close()
    conn.close()
    return clientes

#Endpoint para obtener un cliente por su cuenta_cliente
@router.get("/clientes/{cuenta_cliente}")
def read_cliente(cuenta_cliente: str):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM clientes WHERE cuenta_cliente = %s", (cuenta_cliente,))
    cliente = cursor.fetchone()
    cursor.close()
    conn.close()
    return cliente

