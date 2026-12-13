"""Reservas: disponibilidad, validación, duraciones y una pista a la vez."""

import re

import pytest

from ayudas import HOY, MANANA, codigo_de, h, reservar
from reservas.db import get_db


def test_disponibilidad_muestra_cuadricula(client):
    r = client.get("/")
    assert r.status_code == 200
    html = r.get_data(as_text=True)
    assert "Pista 1" in html and "Pista 3" in html
    # Hoy a las 10:30: 9:00, 9:30, 10:00 y 10:30 ya no están disponibles (4 × 3 pistas),
    # y a las 21:30 no cabe ni una reserva de 60 min (1 × 3 pistas).
    assert html.count("celda--no-disponible") == 15



def test_reserva_correcta_redirige_a_confirmacion(client):
    r = reservar(client)
    assert r.status_code == 302
    codigo = codigo_de(r)
    assert re.fullmatch(r"PR-[A-Z2-9]{6}", codigo)
    pagina = client.get(f"/reserva/{codigo}").get_data(as_text=True)
    assert "Reserva confirmada" in pagina and codigo in pagina and "18:00 – 19:00" in pagina



def test_franja_reservada_aparece_ocupada(client):
    reservar(client)
    html = client.get(f"/?fecha={MANANA}").get_data(as_text=True)
    assert html.count("celda--ocupada") == 1
    assert 'rowspan="2"' in html



def test_no_permite_doble_reserva(client):
    reservar(client)
    r = reservar(client, email="otro@example.com")
    assert r.status_code == 422
    assert "acaba de ser reservada" in r.get_data(as_text=True)



def test_no_permite_reservar_en_el_pasado(client):
    r = reservar(client, fecha=HOY, inicio=h("10:00"))
    assert r.status_code == 422
    assert "ya ha empezado" in r.get_data(as_text=True)



def test_no_permite_mas_de_14_dias(client):
    r = reservar(client, fecha="2026-12-22")
    assert r.status_code == 422
    assert "14 días" in r.get_data(as_text=True)



def test_maximo_dos_reservas_por_email_y_dia(client):
    assert reservar(client, inicio=h("16:00")).status_code == 302
    assert reservar(client, inicio=h("18:00")).status_code == 302
    r = reservar(client, inicio=h("20:00"))
    assert r.status_code == 422
    assert "máximo" in r.get_data(as_text=True)



@pytest.mark.parametrize("campo,valor", [
    ("email", "no-es-un-email"),
    ("telefono", "12"),
    ("nombre", ""),
    ("duracion", "45"),
])
def test_valida_los_datos(client, campo, valor):
    assert reservar(client, **{campo: valor}).status_code == 422



@pytest.mark.parametrize("consulta", [
    f"pista=1&fecha={MANANA}&inicio={h('22:00')}",   # fuera de horario
    f"pista=1&fecha={MANANA}&inicio={h('18:15')}",   # no es una media hora
    f"pista=9&fecha={MANANA}&inicio={h('18:00')}",   # pista inexistente
])
def test_franja_no_valida_da_400(client, consulta):
    assert client.get(f"/reservar?{consulta}").status_code == 400



def test_email_se_normaliza(client, app):
    reservar(client, email="  ANA@Example.COM ")
    with app.app_context():
        assert get_db().execute("SELECT email FROM reservas").fetchone()[0] == "ana@example.com"



def test_reserva_de_90_minutos_ocupa_tres_medias_horas(client, app):
    codigo = codigo_de(reservar(client, duracion=90))
    assert "18:00 – 19:30" in client.get(f"/reserva/{codigo}").get_data(as_text=True)
    assert 'rowspan="3"' in client.get(f"/?fecha={MANANA}").get_data(as_text=True)
    with app.app_context():
        minutos = [f[0] for f in get_db().execute("SELECT minuto FROM ocupaciones ORDER BY minuto")]
    assert minutos == [h("18:00"), h("18:30"), h("19:00")]



@pytest.mark.parametrize("inicio,ok", [
    ("17:00", False),  # 17:00–18:30 pisa el comienzo
    ("17:30", False),  # 17:30–18:30 (60) pisa el comienzo
    ("18:30", False),  # empieza en mitad de la reserva
    ("19:00", False),  # 19:00 todavía está ocupada
    ("19:30", True),   # justo después
    ("16:30", True),   # termina justo antes (16:30–18:00 con 90)
])
def test_solapes_con_reserva_de_90(client, inicio, ok):
    reservar(client, duracion=90)  # 18:00–19:30
    duracion = 90 if inicio in ("17:00", "16:30") else 60
    r = reservar(client, inicio=h(inicio), duracion=duracion, email="otro@example.com")
    assert (r.status_code == 302) is ok



def test_no_se_puede_terminar_despues_del_cierre(client):
    r = reservar(client, inicio=h("21:00"), duracion=90)
    assert r.status_code == 422
    assert "cierre" in r.get_data(as_text=True)
    # El formulario a las 21:00 ofrece 60 min pero desactiva 90
    html = client.get(f"/reservar?pista=1&fecha={MANANA}&inicio={h('21:00')}").get_data(as_text=True)
    assert html.count("disabled") == 1



def test_formulario_desactiva_90_si_no_cabe(client):
    reservar(client, inicio=h("19:00"))  # 19:00–20:00
    html = client.get(f"/reservar?pista=1&fecha={MANANA}&inicio={h('18:00')}").get_data(as_text=True)
    assert 'value="60" required\n                 \n                 checked' in html
    assert "90 min" in html and "no disponible" in html



def test_hueco_de_media_hora_no_es_reservable(client):
    reservar(client, inicio=h("18:00"))                                   # 18:00–19:00
    reservar(client, inicio=h("19:30"), email="otro@example.com")         # 19:30–20:30
    r = client.get(f"/reservar?pista=1&fecha={MANANA}&inicio={h('19:00')}")
    assert r.status_code == 302  # no cabe ni una reserva de 60 min



def test_mismo_email_no_puede_reservar_dos_pistas_a_la_vez(client):
    reservar(client, duracion=90)                                    # pista 1, 18:00–19:30
    r = reservar(client, pista=2, inicio=h("18:00"))                 # misma hora, otra pista
    assert r.status_code == 422
    html = r.get_data(as_text=True)
    assert "dos pistas a la vez" in html and "18:00 a 19:30" in html and "Pista 1" in html



@pytest.mark.parametrize("inicio,duracion,ok", [
    ("19:00", 60, False),   # empieza dentro de la reserva (solape parcial)
    ("17:00", 90, False),   # 17:00–18:30 termina dentro
    ("17:30", 90, False),   # 17:30–19:00 dentro
    ("19:30", 60, True),    # justo a continuación
    ("16:30", 90, True),    # 16:30–18:00 termina justo cuando empieza
])
def test_solape_del_mismo_email_en_otra_pista(client, inicio, duracion, ok):
    reservar(client, duracion=90)                                    # pista 1, 18:00–19:30
    r = reservar(client, pista=3, inicio=h(inicio), duracion=duracion)
    assert (r.status_code == 302) is ok



def test_otra_persona_si_puede_reservar_a_la_misma_hora_en_otra_pista(client):
    reservar(client)
    assert reservar(client, pista=2, email="otro@example.com").status_code == 302



def test_reserva_cancelada_no_cuenta_como_solape(client):
    codigo = codigo_de(reservar(client))
    client.post("/cancelar", data={"codigo": codigo, "email": "ana@example.com"})
    assert reservar(client, pista=2).status_code == 302
