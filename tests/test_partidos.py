"""Puntos, niveles, partidos abiertos y gestión de jugadores."""

from datetime import datetime

import pytest

from ayudas import AHORA, DESPUES, HOY, MANANA, codigo_de, h, reservar, unirse
from reservas import servicios as sv
from reservas.db import get_db


def test_niveles_segun_puntos():
    assert [sv.nivel_de(p)["numero"] for p in (0, 99, 100, 249, 250, 499, 500, 2000)] == [1, 1, 2, 2, 3, 3, 4, 4]
    intermedio = sv.nivel_de(175)
    assert (intermedio["nombre"], intermedio["siguiente"], intermedio["faltan"], intermedio["progreso"]) == \
        ("Intermedio", "Avanzado", 75, 50)
    assert sv.nivel_de(600)["siguiente"] is None



def test_puntos_por_partidos_jugados(client, app):
    reservar(client, duracion=90)                                        # 15 puntos al terminar
    reservar(client, pista=2, inicio=h("10:00"), duracion=60)            # 10 puntos
    cancelada = codigo_de(reservar(client, fecha=HOY, pista=3, inicio=h("14:00")))
    client.post("/cancelar", data={"codigo": cancelada, "email": "ana@example.com"})
    with app.app_context():
        db = get_db()
        assert sv.obtener_jugador(db, "ana@example.com", AHORA)["puntos"] == 0      # aún no se han jugado
        ana = sv.obtener_jugador(db, "ANA@example.com", DESPUES)
        assert (ana["puntos"], ana["partidos"]) == (25, 2)                          # la cancelada no cuenta
        # Termina a las 19:30 de mañana: a las 19:00 todavía no cuenta
        assert sv.obtener_jugador(db, "ana@example.com", datetime(2026, 12, 8, 19, 0))["puntos"] == 10



def test_partido_abierto_aparece_y_se_filtra_por_nivel(client):
    codigo = codigo_de(reservar(client, abierta=1))
    reservar(client, pista=2, email="otra@example.com")                  # no abierta: no aparece
    html = client.get("/partidos").get_data(as_text=True)
    assert codigo in html and html.count("Apuntarme") == 1
    assert codigo in client.get("/partidos?nivel=1").get_data(as_text=True)
    assert codigo not in client.get("/partidos?nivel=3").get_data(as_text=True)
    assert "Busca 3 jugadores" in client.get(f"/?fecha={MANANA}").get_data(as_text=True)



def test_unirse_a_un_partido_hasta_completarlo(client, app):
    codigo = codigo_de(reservar(client, abierta=1))
    assert unirse(client, codigo).status_code == 302
    assert "Ya estás apuntado" in unirse(client, codigo).get_data(as_text=True)
    assert "lo reservaste tú" in unirse(client, codigo, email="ana@example.com").get_data(as_text=True)
    assert unirse(client, codigo, "Carla Ros", "carla@example.com").status_code == 302
    assert unirse(client, codigo, "Dani Gil", "dani@example.com").status_code == 302
    r = unirse(client, codigo, "Eva Sanz", "eva@example.com")
    assert r.status_code == 422 and "completo" in r.get_data(as_text=True)
    assert codigo not in client.get("/partidos").get_data(as_text=True)      # sin plazas: ya no se lista
    with app.app_context():
        # Los apuntados también suman puntos cuando el partido se juega
        assert sv.obtener_jugador(get_db(), "bruno@example.com", DESPUES)["puntos"] == 10



def test_no_se_puede_unir_a_un_partido_que_coincide_con_otra_reserva(client):
    codigo = codigo_de(reservar(client, abierta=1))                                  # 18:00 – 19:00
    reservar(client, pista=2, inicio=h("18:30"), email="bruno@example.com")
    r = unirse(client, codigo)
    assert r.status_code == 422 and "coincide" in r.get_data(as_text=True)



def test_apuntado_no_puede_reservar_otra_pista_a_la_vez(client):
    codigo = codigo_de(reservar(client, abierta=1))                                  # 18:00 – 19:00
    unirse(client, codigo)
    r = reservar(client, pista=2, inicio=h("18:30"), email="bruno@example.com")
    assert r.status_code == 422 and "coincide" in r.get_data(as_text=True)
    assert reservar(client, pista=2, inicio=h("19:00"), email="bruno@example.com").status_code == 302



def test_salir_de_un_partido(client, app):
    codigo = codigo_de(reservar(client, abierta=1))
    unirse(client, codigo)
    client.post(f"/partidos/{codigo}/salir", data={"email": "bruno@example.com"})
    with app.app_context():
        assert sv.participantes_de(get_db(), sv.obtener_reserva(get_db(), codigo)["id"]) == []
    # Partido de hoy a las 12:00 (dentro de 1,5 h): ya no se puede salir
    hoy = codigo_de(reservar(client, fecha=HOY, inicio=h("12:00"), abierta=1))
    unirse(client, hoy)
    client.post(f"/partidos/{hoy}/salir", data={"email": "bruno@example.com"})
    with app.app_context():
        assert len(sv.participantes_de(get_db(), sv.obtener_reserva(get_db(), hoy)["id"])) == 1



def test_mis_reservas_muestra_nivel_y_partidos(client):
    codigo = codigo_de(reservar(client, abierta=1))
    unirse(client, codigo)
    html = client.post("/mis-reservas", data={"email": "bruno@example.com"}).get_data(as_text=True)
    assert "Tu nivel" in html and "Iniciación" in html and "Salir del partido" in html



def test_admin_jugadores_requiere_login(client):
    assert client.get("/admin/jugadores").status_code == 302
    assert client.post("/admin/jugadores/puntos", data={"email": "x@example.com", "puntos": "100"}).status_code == 302



def test_admin_asigna_puntos_a_un_jugador_nuevo(admin, app):
    admin.post("/admin/jugadores/puntos", data={"email": "Nuevo@Example.com", "nombre": "Nuevo Jugador",
                                                "puntos": "260", "motivo": "Prueba de nivel"})
    html = admin.get("/admin/jugadores").get_data(as_text=True)
    assert "Nuevo Jugador" in html and "Avanzado" in html and "Prueba de nivel" in html
    with app.app_context():
        db = get_db()
        assert sv.obtener_jugador(db, "nuevo@example.com", AHORA)["puntos"] == 260
        # Su nivel cuenta en los partidos: si se apunta, sube el nivel medio
        with pytest.raises(sv.JugadorError, match="negativos"):
            sv.ajustar_puntos(db, "nuevo@example.com", None, -300, "", AHORA)
        with pytest.raises(sv.JugadorError, match="nombre"):
            sv.ajustar_puntos(db, "sin.nombre@example.com", "", 50, "", AHORA)
        with pytest.raises(sv.JugadorError, match="entre 1 y"):
            sv.ajustar_puntos(db, "nuevo@example.com", None, 0, "", AHORA)



def test_admin_sube_de_nivel(admin, client, app):
    reservar(client)                                                   # Ana: 0 puntos -> Iniciación
    admin.post("/admin/jugadores/subir", data={"email": "ana@example.com"})
    with app.app_context():
        db = get_db()
        ana = sv.obtener_jugador(db, "ana@example.com", AHORA)
        assert (ana["puntos"], ana["nivel"]["nombre"]) == (100, "Intermedio")
        for _ in range(2):
            sv.subir_nivel(db, "ana@example.com", AHORA)
        assert sv.obtener_jugador(db, "ana@example.com", AHORA)["nivel"]["nombre"] == "Experto"
        with pytest.raises(sv.JugadorError, match="máximo"):
            sv.subir_nivel(db, "ana@example.com", AHORA)



def test_nivel_medio_del_partido(client, admin):
    codigo = codigo_de(reservar(client, abierta=1))
    unirse(client, codigo)
    admin.post("/admin/jugadores/puntos", data={"email": "bruno@example.com", "nombre": "Bruno Paz", "puntos": "600"})
    # Ana 0 puntos + Bruno 600 -> media 300 -> Avanzado
    assert codigo in client.get("/partidos?nivel=3").get_data(as_text=True)
    assert codigo not in client.get("/partidos?nivel=1").get_data(as_text=True)
