import os
import psycopg2

# Valores por defecto para Supabase (PostgreSQL).
# Se pueden sobrescribir con variables de entorno o en .streamlit/secrets.toml.


def _leer_config(nombre, defecto=None):
    valor = os.getenv(nombre)
    if valor:
        return valor
    try:
        import streamlit as st

        return st.secrets.get(nombre, defecto)
    except Exception:
        return defecto


DB_HOST = _leer_config("REFUGIO_DB_HOST", "aws-2-us-east-1.pooler.supabase.com")
DB_PORT = int(_leer_config("REFUGIO_DB_PORT", "6543"))
DB_NAME = _leer_config("REFUGIO_DB_NAME", "postgres")


def establecer_conexion(usuario="postgres.hwqzrtwolirlwokcpvjo", contrasena=""):
    contrasena_final = contrasena if contrasena else _leer_config("REFUGIO_APP_PASSWORD", "karlita11C11*")
    return psycopg2.connect(
        host=DB_HOST,
        user=usuario,
        password=contrasena_final,
        dbname=DB_NAME,
        port=DB_PORT,
        sslmode="require",
        connect_timeout=10,
    )


def establecer_conexion_app():
    """Conexión para cuentas registradas desde la página."""
    usuario = _leer_config("REFUGIO_APP_USER", "postgres.hwqzrtwolirlwokcpvjo")
    contrasena = _leer_config("REFUGIO_APP_PASSWORD", "karlita11C11*")
    if not usuario or not contrasena:
        raise psycopg2.OperationalError(
            "Falta configurar REFUGIO_APP_USER y REFUGIO_APP_PASSWORD."
        )
    return establecer_conexion(usuario, contrasena)