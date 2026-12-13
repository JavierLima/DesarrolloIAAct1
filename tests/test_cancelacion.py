"""Mis reservas y cancelación."""

from ayudas import HOY, MANANA, codigo_de, h, reservar
from reservas.db import get_db


def test_mis_reservas(client):
    codigo = codigo_de(reservar(client))
    html = client.post("/mis-reservas", data={"email": "ana@example.com"}).get_data(as_text=True)
    assert codigo in html
    # Este navegador ya demostró que es de Ana al reservar; otro email sin clave no se puede consultar
    r = client.post("/mis-reservas", data={"email": "nadie@example.com"})
    assert r.status_code == 401 and "no son correctos" in r.get_data(as_text=True)



def test_cancelar_libera_la_franja(client, app):
    codigo = codigo_de(reservar(client, duracion=90))
    r = client.post("/cancelar", data={"codigo": codigo.lower(), "email": "ana@example.com"})
    assert r.status_code == 302
    assert client.get(f"/?fecha={MANANA}").get_data(as_text=True).count("celda--ocupada") == 0
    with app.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM ocupaciones").fetchone()[0] == 0
    assert reservar(client, email="otro@example.com").status_code == 302



def test_cancelar_con_email_incorrecto(client):
    codigo = codigo_de(reservar(client))
    assert client.post("/cancelar", data={"codigo": codigo, "email": "otro@example.com"}).status_code == 422



def test_no_se_cancela_con_menos_de_2_horas(client):
    codigo = codigo_de(reservar(client, fecha=HOY, inicio=h("12:00")))  # empieza en 1 h 30 min
    r = client.post("/cancelar", data={"codigo": codigo, "email": "ana@example.com"})
    assert r.status_code == 422
    assert "2 horas" in r.get_data(as_text=True)
