"""Panel de administración: login, cancelación, buscador, CSV y ocupación."""

from datetime import datetime

from ayudas import HOY, MANANA, codigo_de, config, datos, h, reservar
from reservas import create_app
from reservas import servicios as sv
from reservas.db import get_db


def test_panel_requiere_login(client):
    r = client.get("/admin/")
    assert r.status_code == 302 and "/admin/login" in r.headers["Location"]
    assert client.get("/admin/exportar.csv").status_code == 302



def test_login_incorrecto(client):
    assert client.post("/admin/login", data={"password": "mala"}).status_code == 401



def test_admin_ve_y_cancela_reservas(admin):
    codigo = codigo_de(reservar(admin, fecha=HOY, inicio=h("12:00")))
    html = admin.get(f"/admin/?fecha={HOY}").get_data(as_text=True)
    assert codigo in html and "ana@example.com" in html
    # El admin puede cancelar aunque falten menos de 2 horas
    assert admin.post(f"/admin/cancelar/{codigo}").status_code == 302
    assert "Cancelada" in admin.get(f"/admin/?fecha={HOY}").get_data(as_text=True)



def test_login_no_redirige_fuera_del_sitio(client):
    r = client.post("/admin/login", data={"password": "secreta", "siguiente": "//malicioso.com"})
    assert r.headers["Location"].endswith("/admin/")



def test_buscador_por_nombre_y_email(admin):
    c1 = codigo_de(reservar(admin, nombre="Ana López"))
    c2 = codigo_de(reservar(admin, fecha=HOY, inicio=h("12:00"), nombre="Pedro Gil", email="pedro@club.es"))
    html = admin.get("/admin/?q=lópez").get_data(as_text=True)          # nombre, sin mayúsculas
    assert c1 in html and c2 not in html
    html = admin.get("/admin/?q=CLUB.ES").get_data(as_text=True)        # email
    assert c2 in html and c1 not in html
    for consulta in ("lopez", "LÓPEZ", "Ana Lo"):                          # sin tildes ni mayúsculas
        assert c1 in admin.get(f"/admin/?q={consulta}").get_data(as_text=True)
    c3 = codigo_de(reservar(admin, pista=3, nombre="Álvaro Peña", email="a@example.com"))
    assert c3 in admin.get("/admin/?q=alvaro pena").get_data(as_text=True)
    html = admin.get("/admin/?q=%25").get_data(as_text=True)            # '%' literal, no comodín
    assert "No hay reservas que coincidan" in html



def test_exportar_csv(admin):
    reservar(admin, duracion=90, nombre="=SUMA(A1:A9)")
    reservar(admin, pista=2, nombre="Luis Pérez", email="luis@example.com")
    r = admin.get(f"/admin/exportar.csv?fecha={MANANA}")
    assert r.status_code == 200
    assert r.mimetype == "text/csv"
    assert f"reservas_{MANANA}.csv" in r.headers["Content-Disposition"]
    texto = r.data.decode("utf-8")
    assert texto.startswith("﻿Código;Fecha;Inicio;Fin")
    lineas = texto.strip().split("\r\n")
    assert len(lineas) == 3
    assert ";18:00;19:30;90;Pista 1 · Cristal;'=SUMA(A1:A9);" in texto   # fórmula neutralizada
    assert "Luis Pérez" in texto



def test_ocupacion_semanal(admin, app):
    reservar(admin, duracion=90)                            # martes 8: 3 medias horas
    reservar(admin, pista=2, email="b@example.com")         # martes 8: 2 medias horas
    with app.app_context():
        semana = sv.ocupacion_semana(get_db(), datetime(2026, 12, 10).date())
    assert [d["fecha"].isoformat() for d in (semana[0], semana[-1])] == ["2026-12-07", "2026-12-13"]
    martes = semana[1]
    assert martes["reservas"] == 2 and martes["horas"] == 2.5
    assert martes["ocupacion"] == round(5 * 100 / (3 * 26))
    html = admin.get(f"/admin/?fecha={MANANA}").get_data(as_text=True)
    assert "Ocupación semanal" in html and "del lunes 7 al domingo 13 de diciembre" in html



def test_csrf_rechaza_formularios_sin_token(tmp_path):
    app = create_app(config(tmp_path, CSRF_ENABLED=True))
    assert app.test_client().post("/reservar", data=datos()).status_code == 400
