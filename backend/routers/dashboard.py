

#Router para el dashboard, con endpoints relacionados a estadísticas y resúmenes de datos
from fastapi import APIRouter
from database import get_connection

router = APIRouter()

#Endpoints para KPIs y estadísticas generales

#Enpoint para obtener el total de honorarios pendientes
@router.get("/dashboard/honorarios/pendientes")
def get_honorarios_pendientes():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT SUM(saldo) FROM honorarios WHERE estado = 'Pendiente'")
    total_pendientes = cursor.fetchone()[0] or 0
    cursor.close()
    conn.close()
    return {"total_pendientes": total_pendientes}

#Endpoint para obtener el total de honorarios vencidos
@router.get("/dashboard/honorarios/vencidos")
def get_honorarios_vencidos():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT SUM(saldo) FROM honorarios WHERE estado = 'Vencido'")
    total_vencidos = cursor.fetchone()[0] or 0
    cursor.close()
    conn.close()
    return {"total_vencidos": total_vencidos}

#Endpoint para obtener el total de cobros sin liquidar = estado Cobro Sin Liquidar de tabla Honorarios
@router.get("/dashboard/honorarios/cobros-sin-liquidar")
def get_cobros_sin_liquidar():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT SUM(saldo) FROM honorarios WHERE estado = 'Cobro Sin Liquidar'")
    total_cobros_sin_liquidar = cursor.fetchone()[0] or 0
    cursor.close()
    conn.close()
    return {"total_cobros_sin_liquidar": total_cobros_sin_liquidar}

#Endpoint para distribución de honorarios por cliente y estado
@router.get("/dashboard/honorarios/distribucion")
def get_distribucion_honorarios():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT cl.nombre as cliente, h.estado, SUM(h.saldo) as total
        FROM honorarios h
        JOIN clientes cl ON h.cuenta_cliente = cl.cuenta_cliente
        GROUP BY cl.nombre, h.estado
    """)
    distribucion = cursor.fetchall()
    cursor.close()
    conn.close()
    return distribucion

#Agrupa todos los endpoint en uno solo para el dashboard
@router.get("/dashboard/resumen")
def get_resumen_dashboard():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    
    #Total honorarios pendientes
    cursor.execute("SELECT SUM(saldo) as total_pendientes FROM honorarios WHERE estado = 'Pendiente'")
    total_pendientes = cursor.fetchone()["total_pendientes"] or 0
    
    #Total honorarios vencidos
    cursor.execute("SELECT SUM(saldo) as total_vencidos FROM honorarios WHERE estado = 'Vencido'")
    total_vencidos = cursor.fetchone()["total_vencidos"] or 0
    
    #Total cobros sin liquidar
    cursor.execute("SELECT SUM(saldo) as total_cobros_sin_liquidar FROM honorarios WHERE estado = 'Cobro Sin Liquidar'")
    total_cobros_sin_liquidar = cursor.fetchone()["total_cobros_sin_liquidar"] or 0
    
    #Distribución por cliente y estado
    cursor.execute("""
        SELECT cl.nombre as cliente, h.estado, SUM(h.saldo) as total
        FROM honorarios h
        JOIN clientes cl ON h.cuenta_cliente = cl.cuenta_cliente
        GROUP BY cl.nombre, h.estado
    """)
    distribucion = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return {
        "total_pendientes": total_pendientes,
        "total_vencidos": total_vencidos,
        "total_cobros_sin_liquidar": total_cobros_sin_liquidar,
        "distribucion": distribucion
    }