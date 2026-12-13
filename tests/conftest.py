import pytest

from ayudas import config
from reservas import create_app


@pytest.fixture
def app(tmp_path):
    return create_app(config(tmp_path))


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def otro(app):
    """Otro navegador (otra sesión), que no conoce ninguna clave."""
    return app.test_client()


@pytest.fixture
def admin(app):
    cliente = app.test_client()
    cliente.post("/admin/login", data={"password": "secreta"})
    return cliente
