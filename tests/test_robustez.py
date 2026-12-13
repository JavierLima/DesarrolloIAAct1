"""Gestión de errores, concurrencia, mantenibilidad y escalabilidad: hallazgos E, M y X de la revisión."""
import sqlite3
import threading
import time
from datetime import date, datetime
from zoneinfo import ZoneInfo

import pytest

from ayudas import AHORA, MANANA, codigo_de, config, h, reservar, unirse
from reservas import create_app
from reservas import servicios as sv
from reservas.db import conectar, get_db
from reservas.servicios import reservas as modulo_reservas

# --------------------------------------------------------------------------- E1: concurrencia


def test_e1_dos_reservas_simultaneas_no_se_saltan_rn8(app, monkeypatch):
    """Dos peticiones a la vez del mismo email en pistas distintas: solo una puede salir adelante.

    Se retrasa la comprobación de solapes para forzar que ambas comprueben antes de que ninguna escriba.
    Sin `BEGIN IMMEDIATE`, las dos pasaban la comprobación.
    """
    original = modulo_reservas.reserva_solapada_del_email

    def lenta(*args, **kwargs):
        resultado = original(*args, **kwargs)
        time.sleep(0.3)
        return resultado

    monkeypatch.setattr(modulo_reservas, "reserva_solapada_del_email", lenta)
    ruta = app.config["DATABASE"]
    resultados, barrera = [], threading.Barrier(2)

    def intento(pista):
        db = conectar(ruta)
        datos = sv.DatosReserva(pista, date.fromisoformat(MANANA), h("18:00"), 60, "Ana", "ana@example.com",
                                "600123456")
        barrera.wait()
        try:
            sv.crear_reserva(db, datos, AHORA, identificado=True)
            resultados.append("ok")
        except sv.ReservaError as exc:
            resultados.append(str(exc))
        finally:
            db.close()

    hilos = [threading.Thread(target=intento, args=(p,)) for p in (1, 2)]
    for hilo in hilos:
        hilo.start()
    for hilo in hilos:
        hilo.join()
    assert resultados.count("ok") == 1
    assert any("dos pistas a la vez" in r for r in resultados)


def test_e1_error_dentro_de_la_transaccion_deshace_todo(app):
    with app.app_context():
        db = get_db()
        with pytest.raises(RuntimeError), sv.transaccion(db):
            db.execute("INSERT INTO jugadores (email, nombre, creado_en) VALUES ('x@example.com', 'X', '2026')")
            raise RuntimeError("fallo a mitad")
        assert db.execute("SELECT COUNT(*) FROM jugadores").fetchone()[0] == 0


# --------------------------------------------------------------------------- E2: errores de integridad


def test_e2_un_error_de_integridad_inesperado_no_se_disfraza(app):
    datos = sv.DatosReserva(1, date.fromisoformat(MANANA), h("18:00"), 45, "Ana", "ana@example.com", "600123456")
    with app.app_context(), pytest.raises(sqlite3.IntegrityError):
        sv.insertar_reserva(get_db(), datos, AHORA)       # duración 45: la rechaza el CHECK de la tabla


# --------------------------------------------------------------------------- E3: base de datos ocupada


def test_e3_base_de_datos_bloqueada_da_503(app, client, monkeypatch):
    def bloqueada(*_args):
        raise sqlite3.OperationalError("database is locked")

    monkeypatch.setattr(sv, "ocupacion_dia", bloqueada)
    r = client.get("/")
    assert r.status_code == 503 and "Servicio ocupado" in r.get_data(as_text=True)


def test_e3_modo_wal(app):
    with app.app_context():
        assert get_db().execute("PRAGMA journal_mode").fetchone()[0] == "wal"


# --------------------------------------------------------------------------- E4: registro


def test_e4_se_auditan_las_acciones(client, admin, caplog):
    caplog.set_level("INFO")
    codigo = codigo_de(reservar(client))
    admin.post(f"/admin/cancelar/{codigo}")
    admin.post("/admin/login", data={"password": "mala"})
    texto = caplog.text
    assert f"reserva_creada codigo={codigo}" in texto
    assert f"reserva_cancelada codigo={codigo}" in texto and "por=admin" in texto
    assert "admin_login_fallido" in texto and "ip=127.0.0.1" in texto


def test_e4_los_errores_500_quedan_registrados(tmp_path, monkeypatch, caplog):
    app = create_app(config(tmp_path, PROPAGATE_EXCEPTIONS=False))

    def roto(*_args):
        raise RuntimeError("fallo de prueba")

    monkeypatch.setattr(sv, "partidos_abiertos", roto)
    assert app.test_client().get("/partidos").status_code == 500
    assert "fallo de prueba" in caplog.text


def test_e4_log_en_archivo(tmp_path):
    ruta = tmp_path / "app.log"
    app = create_app(config(tmp_path, LOG_ARCHIVO=str(ruta)))
    reservar(app.test_client())
    for manejador in __import__("logging").getLogger("reservas").handlers:
        manejador.flush()
    assert "reserva_creada" in ruta.read_text(encoding="utf-8")
    # Se quita el manejador para no escribir en este archivo desde otras pruebas
    raiz = __import__("logging").getLogger("reservas")
    for manejador in list(raiz.handlers):
        if getattr(manejador, "baseFilename", "") == str(ruta):
            raiz.removeHandler(manejador)
            manejador.close()


# --------------------------------------------------------------------------- otros: validación y hora


def test_mis_reservas_valida_el_email(client):
    assert client.post("/mis-reservas", data={"email": "no es un email"}).status_code == 422


def test_la_hora_es_la_del_club(tmp_path):
    app = create_app(config(tmp_path, AHORA=None, ZONA_HORARIA="Pacific/Kiritimati"))   # UTC+14
    with app.app_context():
        from reservas.utils import ahora
        esperado = datetime.now(ZoneInfo("Pacific/Kiritimati")).replace(tzinfo=None)
        assert abs((ahora() - esperado).total_seconds()) < 5 and ahora().tzinfo is None


# --------------------------------------------------------------------------- M2 y M3: configuración y migraciones


def test_m2_configuracion_del_club(tmp_path):
    conf = sv.cargar_configuracion(sv.comun.RUTA_CONFIG)
    assert conf["APERTURA"] == h("09:00") and len(conf["PISTAS"]) == 3
    malo = tmp_path / "club.toml"
    malo.write_text(sv.comun.RUTA_CONFIG.read_text(encoding="utf-8").replace('cierre = "22:00"', 'cierre = "08:00"'),
                    encoding="utf-8")
    with pytest.raises(sv.ConfiguracionError, match="apertura debe ser anterior"):
        sv.cargar_configuracion(malo)
    with pytest.raises(sv.ConfiguracionError):
        sv.cargar_configuracion(tmp_path / "no_existe.toml")


def test_m2_el_pie_usa_la_configuracion(client):
    assert "Abierto de 09:00 a 22:00" in client.get("/").get_data(as_text=True)


def test_m3_base_de_datos_nueva_en_la_ultima_version(app):
    with app.app_context():
        db = get_db()
        assert db.execute("PRAGMA user_version").fetchone()[0] == 4
        assert db.execute("SELECT COUNT(*) FROM sqlite_master WHERE name = 'reservas_con_apuntados'").fetchone()[0]


def test_m3_migra_v3_a_v4(tmp_path):
    ruta = tmp_path / "test.sqlite3"
    app = create_app(config(tmp_path))
    with app.app_context():
        get_db().close()
    # Se fabrica una base de datos v3 quitando lo que añade la v4
    con = sqlite3.connect(ruta)
    con.executescript("""
        DROP VIEW reservas_con_apuntados;
        ALTER TABLE jugadores DROP COLUMN clave_hash; ALTER TABLE jugadores DROP COLUMN busqueda;
        ALTER TABLE reservas DROP COLUMN busqueda;
        INSERT INTO reservas (codigo, pista, fecha, inicio, duracion, nombre, email, telefono, creada_en)
        VALUES ('PR-AAAAAA', 1, '2026-12-08', 1080, 60, 'Álvaro Peña', 'alvaro@example.com', '600123456',
                '2026-12-01T10:00:00');
        INSERT INTO jugadores (email, nombre, creado_en) VALUES ('alvaro@example.com', 'Álvaro Peña', '2026-12-01');
        PRAGMA user_version = 3;
    """)
    con.close()
    app = create_app(config(tmp_path))
    with app.app_context():
        db = get_db()
        assert db.execute("PRAGMA user_version").fetchone()[0] == 4
        assert db.execute("SELECT clave_hash FROM jugadores").fetchone()[0] is None   # sin clave: la da el admin
        assert [r["codigo"] for r in sv.buscar_reservas(db, "alvaro pena")] == ["PR-AAAAAA"]


# --------------------------------------------------------------------------- X1–X4: escalabilidad


def _contar_consultas(db, funcion):
    consultas = []
    db.set_trace_callback(consultas.append)
    try:
        funcion()
    finally:
        db.set_trace_callback(None)
    return len(consultas)


def test_x1_x2_partidos_abiertos_con_consultas_constantes(client, app):
    def crear_partidos(n, desde):
        for i in range(n):
            codigo = codigo_de(reservar(client, pista=1 + i % 3, inicio=h("09:00") + 90 * (desde + i),
                                        email=f"t{desde + i}@example.com", abierta=1))
            unirse(client, codigo, "Bruno Paz", f"b{desde + i}@example.com")

    crear_partidos(1, 0)
    with app.app_context():
        una = _contar_consultas(get_db(), lambda: sv.partidos_abiertos(get_db(), AHORA))
    crear_partidos(4, 1)
    with app.app_context():
        db = get_db()
        assert len(sv.partidos_abiertos(db, AHORA)) == 5
        assert _contar_consultas(db, lambda: sv.partidos_abiertos(db, AHORA)) == una == 3


def test_x1_puntos_solo_de_los_jugadores_pedidos(admin, app):
    for email, puntos in (("a@example.com", 100), ("b@example.com", 300), ("c@example.com", 600)):
        admin.post("/admin/jugadores/puntos", data={"email": email, "nombre": "Jugador", "puntos": puntos})
    with app.app_context():
        assert sv.puntos_de(get_db(), ["b@example.com", "c@example.com"], AHORA) == \
            {"b@example.com": 300, "c@example.com": 600}


def test_x3_la_busqueda_no_llama_a_python_por_fila(admin, app):
    reservar(admin, nombre="Álvaro Peña")
    with app.app_context():
        db = get_db()
        llamadas = []
        db.create_function("normalizar", 1, lambda t: llamadas.append(t) or t)
        assert len(sv.buscar_reservas(db, "ALVARO")) == 1
        assert llamadas == []


def test_x4_la_secret_key_se_guarda_y_se_reutiliza(tmp_path, monkeypatch):
    monkeypatch.delenv("SECRET_KEY", raising=False)
    extra = {"SECRET_KEY": None, "ARCHIVO_SECRET_KEY": str(tmp_path / "secret_key")}
    clave1 = create_app(config(tmp_path, **extra)).config["SECRET_KEY"]
    clave2 = create_app(config(tmp_path, **extra)).config["SECRET_KEY"]
    assert clave1 == clave2 and len(clave1) == 64
