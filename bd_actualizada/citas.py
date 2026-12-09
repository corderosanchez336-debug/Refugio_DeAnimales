"""Citas para visitar y conocer a una mascota del refugio."""
import datetime

import psycopg2

ESTADOS_CITA = ["PENDIENTE", "CONFIRMADA", "CANCELADA"]


def horarios_disponibles():
    """Horarios de visita: de 9:00 a 16:30, cada 30 minutos."""
    return [
        datetime.time(h, m) for h in range(9, 17) for m in (0, 30)
    ]


def obtener_mascotas_para_cita(conexion):
    """Mascotas que aún no han sido adoptadas: (mascota_id, nombre, especie)."""
    with conexion.cursor() as cursor:
        cursor.execute(
            """
            SELECT mascota_id, nombre, especie
            FROM mascotas
            WHERE UPPER(REPLACE(estado_adopcion, '_', ' ')) <> 'ADOPTADO'
            ORDER BY nombre
            """
        )
        return cursor.fetchall()


def agendar_cita(conexion, solicitante, mascota_id, fecha_hora, motivo):
    """Crea una cita PENDIENTE. Devuelve el id de la cita."""
    if fecha_hora <= datetime.datetime.now():
        raise ValueError("La cita debe ser en una fecha y hora futura.")

    with conexion.cursor() as cursor:
        try:
            cursor.execute(
                """
                SELECT 1 FROM citas
                WHERE mascota_id = %s AND fecha_hora = %s AND estado <> 'CANCELADA'
                LIMIT 1
                """,
                (mascota_id, fecha_hora),
            )
            if cursor.fetchone():
                raise ValueError(
                    "Esa mascota ya tiene una cita a esa hora. Elige otro horario."
                )
            cursor.execute(
                """
                INSERT INTO citas (solicitante, mascota_id, fecha_hora, motivo)
                VALUES (%s, %s, %s, %s)
                RETURNING cita_id
                """,
                (solicitante, mascota_id, fecha_hora, (motivo or "").strip() or None),
            )
            fila = cursor.fetchone()
            nuevo_id = fila[0] if fila else None
            conexion.commit()
            return nuevo_id
        except (ValueError, psycopg2.Error):
            conexion.rollback()
            raise


def obtener_citas(conexion, solicitante=None):
    """Citas con nombre de mascota. Si se indica solicitante, solo las suyas.
    Columnas: ID, Mascota, Fecha y hora, Motivo, Estado, Solicitante."""
    consulta = """
        SELECT c.cita_id, m.nombre, c.fecha_hora, c.motivo, c.estado, c.solicitante
        FROM citas c
        JOIN mascotas m ON m.mascota_id = c.mascota_id
    """
    parametros = ()
    if solicitante is not None:
        consulta += " WHERE c.solicitante = %s"
        parametros = (solicitante,)
    consulta += " ORDER BY c.fecha_hora DESC, c.cita_id DESC"
    with conexion.cursor() as cursor:
        cursor.execute(consulta, parametros)
        return cursor.fetchall()


def cancelar_cita(conexion, cita_id, solicitante):
    """Cancela una cita propia. Devuelve cuántas se cancelaron (0 o 1)."""
    with conexion.cursor() as cursor:
        cursor.execute(
            """
            UPDATE citas SET estado = 'CANCELADA'
            WHERE cita_id = %s AND solicitante = %s AND estado <> 'CANCELADA'
            """,
            (cita_id, solicitante),
        )
        filas = cursor.rowcount
    conexion.commit()
    return filas


def actualizar_estado_cita(conexion, cita_id, nuevo_estado):
    """Uso del administrador: confirmar o cancelar cualquier cita."""
    if nuevo_estado not in ESTADOS_CITA:
        raise ValueError("Estado de cita no válido.")
    with conexion.cursor() as cursor:
        cursor.execute(
            "UPDATE citas SET estado = %s WHERE cita_id = %s",
            (nuevo_estado, cita_id),
        )
        filas = cursor.rowcount
    conexion.commit()
    return filas
