"""Base de datos: conexión, creación y consultas (CRUD)."""
import sqlite3
from contextlib import closing
from pathlib import Path

CARPETA = Path(__file__).parent
DB_PATH = CARPETA / "rescueopt.db"
SQL_INICIAL = CARPETA / "rescueopt.sql"


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row          # fila["nombre"] en vez de fila[1]
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(reiniciar=False):
    """Crea la base de datos con los datos de ejemplo si no existe (o si se pide reiniciar)."""
    if DB_PATH.exists() and not reiniciar:
        return
    with open(SQL_INICIAL, encoding="utf-8") as f:
        script = f.read()
    with closing(get_conn()) as conn, conn:
        conn.executescript(script)


# ---------- Mapa ----------

def obtener_tramos():
    with closing(get_conn()) as conn:
        return conn.execute("SELECT origen, destino, minutos FROM tramo").fetchall()


# ---------- Camiones ----------

def obtener_camiones(solo_libres=False):
    sql = "SELECT * FROM camion"
    if solo_libres:
        sql += " WHERE disponible = 1"
    with closing(get_conn()) as conn:
        return conn.execute(sql + " ORDER BY id").fetchall()


# ---------- Emergencias ----------

def obtener_emergencias(solo_pendientes=False):
    sql = """SELECT e.id, e.tipo, e.barrio, e.minutos, c.nombre AS camion
             FROM emergencia e LEFT JOIN camion c ON c.id = e.camion_id"""
    if solo_pendientes:
        sql += " WHERE e.camion_id IS NULL"
    with closing(get_conn()) as conn:
        return conn.execute(sql + " ORDER BY e.id").fetchall()


def crear_emergencia(tipo, barrio):
    with closing(get_conn()) as conn, conn:
        conn.execute("INSERT INTO emergencia (tipo, barrio) VALUES (?, ?)", (tipo, barrio))


def guardar_asignacion(asignaciones):
    """asignaciones = [(emergencia_id, camion_id, minutos), ...].

    Todo en una transacción: o se guardan todas o ninguna.
    """
    with closing(get_conn()) as conn, conn:
        for emergencia_id, camion_id, minutos in asignaciones:
            conn.execute("UPDATE emergencia SET camion_id = ?, minutos = ? WHERE id = ?",
                         (camion_id, minutos, emergencia_id))
            conn.execute("UPDATE camion SET disponible = 0 WHERE id = ?", (camion_id,))
