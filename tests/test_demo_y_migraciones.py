"""Datos de demostración y migraciones del esquema."""

import sqlite3

from ayudas import AHORA, codigo_de, config, h, reservar
from reservas import create_app
from reservas import servicios as sv
from reservas.db import get_db


def test_datos_demo_respetan_las_reglas(tmp_path):
    app = create_app(config(tmp_path, DATOS_DEMO=True))
    with app.app_context():
        db = get_db()
        assert db.execute("SELECT COUNT(*) FROM reservas").fetchone()[0] > 50
        # Las ocupaciones cuadran con las reservas activas (sin solapes gracias a la clave primaria)
        esperado = db.execute("SELECT SUM(duracion / 30) FROM reservas WHERE estado = 'activa'").fetchone()[0]
        assert db.execute("SELECT COUNT(*) FROM ocupaciones").fetchone()[0] == esperado
        assert db.execute(
            "SELECT MAX(n) FROM (SELECT COUNT(*) n FROM reservas WHERE estado = 'activa' GROUP BY email, fecha)"
        ).fetchone()[0] <= sv.MAX_RESERVAS_DIA_POR_EMAIL
        assert db.execute("SELECT MAX(inicio + duracion) FROM reservas").fetchone()[0] <= sv.CIERRE
        # Nadie está en dos pistas a la vez
        assert db.execute(
            "SELECT COUNT(*) FROM reservas a JOIN reservas b ON a.email = b.email AND a.fecha = b.fecha "
            "AND a.id < b.id AND a.estado = 'activa' AND b.estado = 'activa' "
            "AND a.inicio < b.inicio + b.duracion AND b.inicio < a.inicio + a.duracion"
        ).fetchone()[0] == 0
        assert len(sv.reservas_futuras_por_email(db, "demo@example.com", AHORA)) == 2
        total = db.execute("SELECT COUNT(*) FROM reservas").fetchone()[0]
    # Un segundo arranque no duplica los datos
    app2 = create_app(config(tmp_path, DATOS_DEMO=True))
    with app2.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM reservas").fetchone()[0] == total



def test_comando_demo_conserva_las_reservas_reales(tmp_path):
    app = create_app(config(tmp_path))
    codigo = codigo_de(reservar(app.test_client(), email="real@gmail.com"))
    runner = app.test_cli_runner()
    assert "Cargadas" in runner.invoke(args=["demo"]).output        # carga aunque haya reservas reales
    assert runner.invoke(args=["demo"]).exit_code != 0              # ya hay datos de demo
    salida = runner.invoke(args=["demo", "--reiniciar"]).output
    assert "Borradas" in salida and "Cargadas" in salida
    with app.app_context():
        db = get_db()
        assert sv.obtener_reserva(db, codigo)["estado"] == "activa"   # la reserva real sigue ahí
        assert db.execute("SELECT COUNT(*) FROM ocupaciones WHERE reserva_id NOT IN "
                          "(SELECT id FROM reservas)").fetchone()[0] == 0



def test_datos_demo_incluyen_partidos_y_niveles(tmp_path):
    app = create_app(config(tmp_path, DATOS_DEMO=True))
    with app.app_context():
        db = get_db()
        assert sv.partidos_abiertos(db, AHORA)
        niveles = {j["nivel"]["numero"] for j in sv.listar_jugadores(db, AHORA)}
        assert len(niveles) >= 3
        assert db.execute("SELECT MAX(n) FROM (SELECT COUNT(*) n FROM participantes GROUP BY reserva_id)"
                          ).fetchone()[0] <= sv.PLAZAS_PARTIDO - 1
        # Nadie juega dos partidos a la vez, contando reservas y partidos a los que se apuntó
        assert db.execute("""
            WITH juega AS (
                SELECT r.id, r.email, r.fecha, r.inicio, r.duracion FROM reservas r WHERE r.estado = 'activa'
                UNION ALL
                SELECT r.id, p.email, r.fecha, r.inicio, r.duracion
                  FROM participantes p JOIN reservas r ON r.id = p.reserva_id WHERE r.estado = 'activa')
            SELECT COUNT(*) FROM juega a JOIN juega b ON a.email = b.email AND a.fecha = b.fecha AND a.id < b.id
             AND a.inicio < b.inicio + b.duracion AND b.inicio < a.inicio + a.duracion""").fetchone()[0] == 0



def test_migra_base_de_datos_de_la_version_anterior(tmp_path):
    ruta = tmp_path / "test.sqlite3"
    con = sqlite3.connect(ruta)
    con.executescript("""
        CREATE TABLE reservas (id INTEGER PRIMARY KEY AUTOINCREMENT, codigo TEXT NOT NULL UNIQUE,
            pista INTEGER NOT NULL, fecha TEXT NOT NULL, hora INTEGER NOT NULL, nombre TEXT NOT NULL,
            email TEXT NOT NULL, telefono TEXT NOT NULL, estado TEXT NOT NULL DEFAULT 'activa',
            creada_en TEXT NOT NULL, cancelada_en TEXT);
        CREATE INDEX ix_reservas_email ON reservas (email);
        INSERT INTO reservas (codigo, pista, fecha, hora, nombre, email, telefono, estado, creada_en)
        VALUES ('PR-AAAAAA', 1, '2026-12-08', 18, 'Ana', 'ana@example.com', '600123456', 'activa',
                '2026-12-01T10:00:00'),
               ('PR-BBBBBB', 2, '2026-12-08', 19, 'Bea', 'bea@example.com', '600123456', 'cancelada',
                '2026-12-01T10:00:00');
    """)
    con.close()

    app = create_app(config(tmp_path))
    with app.app_context():
        db = get_db()
        ana = sv.obtener_reserva(db, "PR-AAAAAA")
        assert (ana["inicio"], ana["duracion"]) == (h("18:00"), 60)
        assert db.execute("SELECT COUNT(*) FROM ocupaciones").fetchone()[0] == 2
        assert db.execute("PRAGMA user_version").fetchone()[0] == 4
        indices = {f[1] for f in db.execute("PRAGMA index_list(reservas)")}
        assert "ix_reservas_email" in indices
    # La franja migrada sigue bloqueada
    assert reservar(app.test_client(), email="otro@example.com").status_code == 422



def test_migra_base_de_datos_v2_a_v3(tmp_path):
    ruta = tmp_path / "test.sqlite3"
    con = sqlite3.connect(ruta)
    con.executescript("""
        CREATE TABLE reservas (id INTEGER PRIMARY KEY AUTOINCREMENT, codigo TEXT NOT NULL UNIQUE,
            pista INTEGER NOT NULL, fecha TEXT NOT NULL, inicio INTEGER NOT NULL, duracion INTEGER NOT NULL,
            nombre TEXT NOT NULL, email TEXT NOT NULL, telefono TEXT NOT NULL, estado TEXT NOT NULL DEFAULT 'activa',
            creada_en TEXT NOT NULL, cancelada_en TEXT);
        INSERT INTO reservas (codigo, pista, fecha, inicio, duracion, nombre, email, telefono, creada_en)
        VALUES ('PR-AAAAAA', 1, '2026-12-01', 1080, 90, 'Ana', 'ana@example.com', '600123456', '2026-11-30T10:00:00');
        PRAGMA user_version = 2;
    """)
    con.close()
    app = create_app(config(tmp_path))
    with app.app_context():
        db = get_db()
        assert sv.obtener_reserva(db, "PR-AAAAAA")["abierta"] == 0
        assert sv.obtener_jugador(db, "ana@example.com", AHORA)["puntos"] == 15   # partido ya jugado
        assert db.execute("PRAGMA user_version").fetchone()[0] == 4
