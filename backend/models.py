# models.py - Modelos Pydantic
#
# Definen la forma de los datos que recibe y devuelve la API.

from pydantic import BaseModel
from typing import Optional
from datetime import date

class ClienteBase(BaseModel):
    cuenta_cliente: str
    cif: Optional[str] = None
    nombre: str

class HonorarioBase(BaseModel):
    asiento: str
    cuenta_cliente: str
    factura: Optional[str] = None
    descripcion: Optional[str] = None
    fecha_asiento: Optional[date] = None
    fecha_vencimiento: Optional[date] = None
    importe: Optional[float] = None
    saldo: Optional[float] = None
    estado: str = "Pendiente"
    cups: Optional[str] = None

class ContactoBase(BaseModel):
    cliente_id: int
    nombre: str
    email: Optional[str] = None
    telefono: Optional[str] = None
    tipo: Optional[str] = None
    principal: bool = False
    instalacion_id: Optional[int] = None

class InstalacionBase(BaseModel):
    cups: str
    cliente_id: int
    nombre: str
    activo: bool = True
    observaciones: Optional[str] = None