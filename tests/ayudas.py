"""Datos y funciones comunes a todas las pruebas."""
import re
from datetime import datetime

# "Ahora" fijo: lunes 7 de diciembre de 2026, 10:30
AHORA = datetime(2026, 12, 7, 10, 30)
HOY = "2026-12-07"
MANANA = "2026-12-08"
DESPUES = datetime(2026, 12, 9, 12, 0)   # dos días después de AHORA: los partidos de mañana ya se han jugado


def h(texto: str) -> int:
    """'18:30' -> 1110 minutos."""
    horas, minutos = texto.split(":")
    return int(horas) * 60 + int(minutos)


def config(tmp_path, **extra):
    base = {
        "TESTING": True,
        "DATABASE": str(tmp_path / "test.sqlite3"),
        "SECRET_KEY": "test",
        "ADMIN_PASSWORD": "secreta",
        "CSRF_ENABLED": False,
        "DATOS_DEMO": False,
        "AHORA": AHORA,
        "LOG_ARCHIVO": None,
    }
    base.update(extra)
    return base


def datos(**cambios):
    base = {"pista": "1", "fecha": MANANA, "inicio": str(h("18:00")), "duracion": "60",
            "nombre": "Ana López", "email": "ana@example.com", "telefono": "600123456"}
    base.update({k: str(v) for k, v in cambios.items()})
    return base


def reservar(client, **cambios):
    return client.post("/reservar", data=datos(**cambios))


def codigo_de(respuesta) -> str:
    return respuesta.headers["Location"].rsplit("/", 1)[-1]


def clave_de(client, respuesta) -> str:
    """Clave de jugador que muestra la confirmación de la primera reserva de un email."""
    html = client.get(respuesta.headers["Location"]).get_data(as_text=True)
    return re.search(r'class="codigo">([A-Z0-9]{4}-[A-Z0-9]{4})<', html).group(1)


def unirse(client, codigo, nombre="Bruno Paz", email="bruno@example.com", **extra):
    return client.post(f"/partidos/{codigo}",
                       data={"nombre": nombre, "email": email, "telefono": "611222333", **extra})
