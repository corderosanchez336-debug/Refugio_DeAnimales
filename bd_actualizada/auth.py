"""Registro e inicio de sesión de usuarios de la aplicación (rol 'usuario').

Las contraseñas se guardan cifradas (PBKDF2-SHA256 con sal), nunca en texto plano.
El administrador sigue entrando con su usuario de MariaDB, como antes.
"""
import hashlib
import hmac
import os
import re

import pymysql

from conexion import establecer_conexion_app

ITERACIONES = 200_000
PATRON_USUARIO = re.compile(r"^[A-Za-z0-9_.-]{4,30}$")


def _hashear(contrasena, sal=None):
    sal = sal or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", contrasena.encode(), sal, ITERACIONES)
    return f"pbkdf2${ITERACIONES}${sal.hex()}${digest.hex()}"


def _verificar(contrasena, guardado):
    try:
        _, iteraciones, sal_hex, digest_hex = guardado.split("$")
        digest = hashlib.pbkdf2_hmac(
            "sha256", contrasena.encode(), bytes.fromhex(sal_hex), int(iteraciones)
        )
        return hmac.compare_digest(digest.hex(), digest_hex)
    except (ValueError, AttributeError):
        return False


def registrar_usuario(nombre_usuario, contrasena):
    """Crea una cuenta con rol 'usuario'. Devuelve (ok, mensaje)."""
    nombre_usuario = nombre_usuario.strip()
    if not PATRON_USUARIO.match(nombre_usuario):
        return False, "El usuario debe tener de 4 a 30 caracteres (letras, números, _ . -)."
    if len(contrasena) < 8:
        return False, "La contraseña debe tener al menos 8 caracteres."

    conexion = None
    try:
        conexion = establecer_conexion_app()
        with conexion.cursor() as cursor:
            cursor.execute(
                "INSERT INTO usuarios_app (nombre_usuario, contrasena_hash, rol) "
                "VALUES (%s, %s, 'usuario')",
                (nombre_usuario, _hashear(contrasena)),
            )
        conexion.commit()
        return True, "Cuenta creada. Ya puedes iniciar sesión."
    except pymysql.err.IntegrityError:
        if conexion:
            conexion.rollback()
        return False, "Ese nombre de usuario ya existe. Elige otro."
    except pymysql.MySQLError as error:
        if conexion:
            conexion.rollback()
        return False, f"No se pudo crear la cuenta: {error}"
    finally:
        if conexion:
            conexion.close()


def verificar_usuario(nombre_usuario, contrasena):
    """Devuelve (True, rol) si las credenciales son válidas; (False, None) si no.
    Lanza pymysql.MySQLError si la base no está disponible."""
    conexion = None
    try:
        conexion = establecer_conexion_app()
        with conexion.cursor() as cursor:
            cursor.execute(
                "SELECT contrasena_hash, rol FROM usuarios_app WHERE nombre_usuario = %s",
                (nombre_usuario.strip(),),
            )
            fila = cursor.fetchone()
        if fila and _verificar(contrasena, fila[0]):
            return True, fila[1]
        return False, None
    finally:
        if conexion:
            conexion.close()
