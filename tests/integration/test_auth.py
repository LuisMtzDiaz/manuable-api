import pytest
from configuration.security import generar_hash_token
from features.tokens_usuarios.models.tokens_usuarios_model import TokenUsuario

def test_login_exitoso(
    client,
    db_test,
    usuario_test
):

    respuesta = client.post(
        "/api/v1/auth/login",
        json={
            "correo": usuario_test.correo,
            "contrasena": "Prueba123"
        }
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert resultado["success"] is True

    datos = resultado["data"]

    assert datos["id_usuario"] == usuario_test.id_usuario
    assert datos["nombre"] == usuario_test.nombre
    assert datos["correo"] == usuario_test.correo
    assert datos["rol"] == "Administrador"

    assert datos["access_token"]
    assert datos["refresh_token"]
    assert datos["token_type"] == "bearer"
    assert datos["expires_in"] > 0

    db_test.refresh(usuario_test)

    assert usuario_test.ultimo_acceso is not None

    token = db_test.query(TokenUsuario).filter(
        TokenUsuario.id_usuario == usuario_test.id_usuario
    ).one()

    assert token.activo is True
    assert token.revocation_date is None

    assert token.access_token == generar_hash_token(
        datos["access_token"]
    )

    assert token.refresh_token == generar_hash_token(
        datos["refresh_token"]
    )



@pytest.mark.parametrize(
    "correo, contrasena",
    [
        ("", "Prueba123"),
        ("admin@ejemplo.com", ""),
        ("inexistente@ejemplo.com", "Prueba123"),
        ("admin@ejemplo.com", "Incorrecta123")
    ]
)
def test_login_credenciales_invalidas(
    client,
    db_test,
    usuario_test,
    correo,
    contrasena
):

    respuesta = client.post(
        "/api/v1/auth/login",
        json={
            "correo": correo,
            "contrasena": contrasena
        }
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert resultado["success"] is False
    assert resultado["message"]
    assert resultado["data"] is None

    tokens = db_test.query(TokenUsuario).filter(
        TokenUsuario.id_usuario == usuario_test.id_usuario
    ).all()

    assert tokens == []


def test_login_usuario_inactivo(
    client,
    db_test,
    usuario_test
):

    usuario_test.activo = False

    db_test.commit()

    respuesta = client.post(
        "/api/v1/auth/login",
        json={
            "correo": usuario_test.correo,
            "contrasena": "Prueba123"
        }
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert resultado["success"] is False
    assert resultado["data"] is None


def test_refresh_token_exitoso(
    client,
    db_test,
    sesion_test
):

    access_token_anterior = sesion_test["access_token"]

    refresh_token_anterior = sesion_test["refresh_token"]

    respuesta = client.post(
        "/api/v1/auth/refresh",
        json={
            "refresh_token": refresh_token_anterior
        }
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert resultado["success"] is True

    datos = resultado["data"]

    assert datos["access_token"] != access_token_anterior

    assert datos["refresh_token"] != refresh_token_anterior

    token_anterior = db_test.query(TokenUsuario).filter(
        TokenUsuario.refresh_token
        == generar_hash_token(refresh_token_anterior)
    ).one()

    assert token_anterior.activo is False
    assert token_anterior.revocation_date is not None

    token_nuevo = db_test.query(TokenUsuario).filter(
        TokenUsuario.refresh_token
        == generar_hash_token(datos["refresh_token"])
    ).one()

    assert token_nuevo.activo is True
    assert token_nuevo.revocation_date is None


@pytest.mark.parametrize(
    "refresh_token",
    [
        "",
        "token-inexistente"
    ]
)
def test_refresh_token_invalido(
    client,
    refresh_token
):

    respuesta = client.post(
        "/api/v1/auth/refresh",
        json={
            "refresh_token": refresh_token
        }
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert resultado["success"] is False
    assert resultado["data"] is None



def test_refresh_token_reutilizado(
    client,
    sesion_test
):

    refresh_token = sesion_test["refresh_token"]

    respuesta_1 = client.post(
        "/api/v1/auth/refresh",
        json={
            "refresh_token": refresh_token
        }
    )

    assert respuesta_1.status_code == 200
    assert respuesta_1.json()["success"] is True

    respuesta_2 = client.post(
        "/api/v1/auth/refresh",
        json={
            "refresh_token": refresh_token
        }
    )

    assert respuesta_2.status_code == 200
    assert respuesta_2.json()["success"] is False


def test_access_token_revocado_por_refresh(
    client,
    sesion_test,
    headers_test
):

    respuesta = client.post(
        "/api/v1/auth/refresh",
        json={
            "refresh_token": sesion_test["refresh_token"]
        }
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["success"] is True

    respuesta_anterior = client.get(
        "/api/v1/leads",
        headers=headers_test
    )

    assert respuesta_anterior.status_code == 401

    access_token_nuevo = respuesta.json()["data"]["access_token"]

    respuesta_nueva = client.get(
        "/api/v1/leads",
        headers={
            "Authorization": f"Bearer {access_token_nuevo}"
        }
    )

    assert respuesta_nueva.status_code == 200
    assert respuesta_nueva.json()["success"] is True


def test_logout_exitoso(
    client,
    db_test,
    sesion_test,
    headers_test
):

    refresh_token = sesion_test["refresh_token"]

    respuesta = client.post(
        "/api/v1/auth/logout",
        json={
            "refresh_token": refresh_token
        }
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["success"] is True

    token = db_test.query(TokenUsuario).filter(
        TokenUsuario.refresh_token
        == generar_hash_token(refresh_token)
    ).one()

    assert token.activo is False
    assert token.revocation_date is not None

    respuesta_leads = client.get(
        "/api/v1/leads",
        headers=headers_test
    )

    assert respuesta_leads.status_code == 401

    respuesta_refresh = client.post(
        "/api/v1/auth/refresh",
        json={
            "refresh_token": refresh_token
        }
    )

    assert respuesta_refresh.status_code == 200
    assert respuesta_refresh.json()["success"] is False


@pytest.mark.parametrize(
    "refresh_token",
    [
        "",
        "token-inexistente"
    ]
)
def test_logout_token_invalido(
    client,
    refresh_token
):

    respuesta = client.post(
        "/api/v1/auth/logout",
        json={
            "refresh_token": refresh_token
        }
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["success"] is False


