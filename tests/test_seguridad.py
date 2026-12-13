"""Seguridad: hallazgos S1–S6 de la revisión crítica (docs/06_revision_critica.md)."""
import time

from ayudas import MANANA, clave_de, codigo_de, config, h, reservar, unirse
from reservas import create_app
from reservas.db import get_db

# --------------------------------------------------------------------------- S1: clave de jugador


def test_s1_mis_reservas_ajenas_exige_la_clave(client, otro):
    r = reservar(client)
    codigo, clave = codigo_de(r), clave_de(client, r)
    # Sin clave, otro navegador no ve nada (ni el código)
    r = otro.post("/mis-reservas", data={"email": "ana@example.com"})
    assert r.status_code == 401 and codigo not in r.get_data(as_text=True)
    r = otro.post("/mis-reservas", data={"email": "ana@example.com", "clave": "AAAA-BBBB"})
    assert r.status_code == 401
    # Con la clave (con o sin guion, en minúsculas) sí
    html = otro.post("/mis-reservas", data={"email": "ana@example.com",
                                             "clave": clave.lower().replace("-", "")}).get_data(as_text=True)
    assert codigo in html


def test_s1_no_se_cancela_una_reserva_ajena_sin_la_clave(client, otro):
    r = reservar(client)
    codigo, clave = codigo_de(r), clave_de(client, r)
    r = otro.post("/cancelar", data={"codigo": codigo, "email": "ana@example.com"})
    assert r.status_code == 422
    assert otro.post("/cancelar", data={"codigo": codigo, "email": "ana@example.com",
                                         "clave": "AAAA-BBBB"}).status_code == 422
    assert otro.post("/cancelar", data={"codigo": codigo, "email": "ana@example.com",
                                         "clave": clave}).status_code == 302


def test_s1_no_se_saca_a_otro_de_un_partido(client, otro, app):
    codigo = codigo_de(reservar(client, abierta=1))
    unirse(client, codigo)                                      # Bruno se apunta desde `client`
    otro.post(f"/partidos/{codigo}/salir", data={"email": "bruno@example.com"})
    with app.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM participantes").fetchone()[0] == 1


def test_s1_olvidar_el_navegador(client):
    reservar(client)
    client.post("/olvidar")
    assert client.post("/mis-reservas", data={"email": "ana@example.com"}).status_code == 401


def test_s1_la_clave_se_muestra_una_sola_vez(client):
    r = reservar(client)
    clave = clave_de(client, r)
    assert clave not in client.get(r.headers["Location"]).get_data(as_text=True)
    # Una segunda reserva del mismo jugador no genera clave nueva
    r2 = reservar(client, inicio=h("12:00"))
    assert "Tu clave de jugador" not in client.get(r2.headers["Location"]).get_data(as_text=True)


def test_s1_solo_se_guarda_el_hash_de_la_clave(client, app):
    clave = clave_de(client, reservar(client))
    with app.app_context():
        guardado = get_db().execute("SELECT clave_hash FROM jugadores").fetchone()[0]
    assert clave not in guardado and len(guardado) == 64


def test_s1_admin_genera_una_clave_nueva(client, otro, admin):
    vieja = clave_de(client, reservar(client))
    html = admin.post("/admin/jugadores/clave", data={"email": "ana@example.com"},
                      follow_redirects=True).get_data(as_text=True)
    nueva = html.split("Nueva clave de jugador para ana@example.com: ")[1][:9]
    assert otro.post("/mis-reservas", data={"email": "ana@example.com", "clave": vieja}).status_code == 401
    assert otro.post("/mis-reservas", data={"email": "ana@example.com", "clave": nueva}).status_code == 200


# --------------------------------------------------------------------------- S2: suplantación


def test_s2_no_se_reserva_con_el_email_de_otro_jugador(client, otro, app):
    reservar(client)                                            # Ana ya es jugadora
    r = reservar(otro, inicio=h("12:00"), nombre="Nombre Falso")
    assert r.status_code == 422 and "clave de jugador" in r.get_data(as_text=True)
    with app.app_context():
        db = get_db()
        assert db.execute("SELECT nombre FROM jugadores").fetchone()[0] == "Ana López"
        assert db.execute("SELECT COUNT(*) FROM reservas").fetchone()[0] == 1


def test_s2_con_la_clave_si_se_reserva_desde_otro_navegador(client, otro):
    clave = clave_de(client, reservar(client))
    assert reservar(otro, inicio=h("12:00"), clave=clave).status_code == 302


def test_s2_no_se_apunta_a_un_partido_con_el_email_de_otro(client, otro):
    codigo = codigo_de(reservar(client, abierta=1))
    reservar(client, pista=2, inicio=h("10:00"), email="bruno@example.com")   # Bruno ya es jugador
    r = unirse(otro, codigo)
    assert r.status_code == 422 and "clave de jugador" in r.get_data(as_text=True)


def test_s2_jugador_antiguo_sin_clave_no_puede_ser_suplantado(app, otro):
    with app.app_context():
        get_db().execute("INSERT INTO jugadores (email, nombre, creado_en) "
                         "VALUES ('viejo@example.com', 'Viejo', '2026-01-01')")
    r = reservar(otro, email="viejo@example.com")
    assert r.status_code == 422 and "Pídela en el club" in r.get_data(as_text=True)


# --------------------------------------------------------------------------- S3: administración


def test_s3_login_bloqueado_tras_5_intentos(client):
    for _ in range(5):
        assert client.post("/admin/login", data={"password": "mala"}).status_code == 401
    # Ni siquiera la contraseña buena entra mientras dure el bloqueo
    assert client.post("/admin/login", data={"password": "secreta"}).status_code == 429


def test_s3_la_sesion_de_admin_caduca(admin):
    with admin.session_transaction() as s:
        s["admin_hasta"] = time.time() - 1
    r = admin.get("/admin/")
    assert r.status_code == 302 and "/admin/login" in r.headers["Location"]


def test_s3_el_login_empieza_una_sesion_nueva(client):
    with client.session_transaction() as s:
        s["dato_anterior"] = "x"
    client.post("/admin/login", data={"password": "secreta"})
    with client.session_transaction() as s:
        assert "dato_anterior" not in s and s["es_admin"]


def test_s3_aviso_de_contrasena_por_defecto(tmp_path):
    app = create_app(config(tmp_path, ADMIN_PASSWORD="admin123"))
    cliente = app.test_client()
    cliente.post("/admin/login", data={"password": "admin123"})
    assert "contraseña de administración por defecto" in cliente.get("/admin/").get_data(as_text=True)


# --------------------------------------------------------------------------- S4: cabeceras


def test_s4_cabeceras_de_seguridad(client):
    r = client.get("/")
    assert "frame-ancestors 'none'" in r.headers["Content-Security-Policy"]
    assert "script-src 'self'" in r.headers["Content-Security-Policy"]
    assert r.headers["X-Frame-Options"] == "DENY"
    assert r.headers["X-Content-Type-Options"] == "nosniff"


def test_s4_cookie_de_sesion_samesite(client):
    r = reservar(client)
    assert "SameSite=Lax" in r.headers["Set-Cookie"] and "HttpOnly" in r.headers["Set-Cookie"]


# --------------------------------------------------------------------------- S5: límite de peticiones


def test_s5_limite_de_reservas_por_ip(tmp_path):
    app = create_app(config(tmp_path, LIMITE_ALTAS=(2, 3600)))
    cliente = app.test_client()
    assert reservar(cliente, email="a1@example.com").status_code == 302
    assert reservar(cliente, pista=2, email="a2@example.com").status_code == 302
    assert reservar(cliente, pista=3, email="a3@example.com").status_code == 429


def test_s5_limite_de_claves_fallidas(client, otro):
    reservar(client)
    for _ in range(10):
        otro.post("/mis-reservas", data={"email": "ana@example.com", "clave": "AAAA-BBBB"})
    assert otro.post("/mis-reservas", data={"email": "ana@example.com", "clave": "AAAA-BBBB"}).status_code == 429


# --------------------------------------------------------------------------- S6: XSS en los avisos de confirmación


def test_s6_nombre_con_comillas_no_inyecta_javascript(client, admin):
    reservar(client, nombre="x');alert(1);//")
    html = admin.get("/admin/jugadores").get_data(as_text=True)
    assert "onsubmit" not in html and "alert(1)" in html          # el nombre se muestra, escapado
    assert 'data-confirmar="¿Subir a x&#39;);alert(1);//' in html


def test_redireccion_con_barra_invertida(client):
    r = client.post("/admin/login", data={"password": "secreta", "siguiente": "/\\malicioso.com"})
    assert r.headers["Location"].endswith("/admin/")


def test_la_clave_no_aparece_en_el_log(client, caplog):
    caplog.set_level("INFO")
    clave = clave_de(client, reservar(client))
    assert "reserva_creada" in caplog.text and clave not in caplog.text


def test_fecha_de_la_cuadricula(client):
    # Comprobación de humo: la página principal sigue funcionando con la CSP y el JS externo
    html = client.get(f"/?fecha={MANANA}").get_data(as_text=True)
    assert "app.js" in html and "data-autoenviar" in html
