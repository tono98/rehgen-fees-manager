# database.py - Gestión de conexión a MySQL
#
# Este módulo centraliza la conexión a la base de datos.
# En vez de abrir y cerrar conexiones en cada endpoint,
# tenemos una función get_connection() que cualquier
# parte de la app puede importar y usar.

import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

# Función para obtener una conexión a la base de datos
# Esta función lee las credenciales de las variables de entorno y devuelve una conexión MySQL.
def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"), # Dirección del servidor MySQL
        user=os.getenv("DB_USER"), # Usuario de la base de datos
        password=os.getenv("DB_PASSWORD"), # Contraseña del usuario
        database=os.getenv("DB_NAME") # Nombre de la base de datos a la que queremos conectarnos
    )
# Al centralizar la conexión, podemos manejar mejor los errores y la configuración.