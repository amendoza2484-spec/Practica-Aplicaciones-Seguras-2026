from fastapi.testclient import TestClient

from app.main import app

cliente = TestClient(app)


def test_inicio():
    r = cliente.get("/")
    assert r.status_code == 200
    assert "mensaje" in r.json()


def test_health_y_cabeceras_de_seguridad():
    r = cliente.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}
    for c in ("content-security-policy", "x-content-type-options",
              "x-frame-options", "strict-transport-security"):
        assert c in r.headers


def test_login_siempre_falla():
    r = cliente.post("/login", json={"usuario": "admin", "clave": "x"})
    assert r.status_code == 401


def test_login_no_registra_la_clave_ni_saltos_de_linea(caplog):
    with caplog.at_level("WARNING", logger="seguridad"):
        cliente.post("/login", json={"usuario": "ana\nfalsa", "clave": "secreta"})
    assert "login_fallido" in caplog.text
    assert "secreta" not in caplog.text
    assert "ana\nfalsa" not in caplog.text