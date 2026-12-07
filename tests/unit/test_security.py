import pytest
import jwt
from datetime import datetime, timedelta, timezone
import configuration.security as security

from configuration.security import (
    generar_hash_contrasena,
    verificar_contrasena,
    generar_access_token,
    validar_access_token,
    generar_refresh_token,
    generar_hash_token
)

@pytest.fixture(autouse=True)
def configurar_seguridad(monkeypatch):

    monkeypatch.setattr(
        security,
        "JWT_SECRET_KEY",
        "clave-exclusiva-para-pruebas-automatizadas-123456789"
    )


# Contraseñas

def test_generar_hash_contrasena():

    contrasena = "Prueba123"

    contrasena_hash = generar_hash_contrasena(contrasena)

    assert contrasena_hash != contrasena
    assert contrasena_hash.startswith("$argon2id$")


def test_verificar_contrasena_correcta():

    contrasena = "Prueba123"

    contrasena_hash = generar_hash_contrasena(contrasena)

    assert verificar_contrasena(
        contrasena,
        contrasena_hash
    ) is True


def test_verificar_contrasena_incorrecta():

    contrasena_hash = generar_hash_contrasena("Prueba123")

    assert verificar_contrasena(
        "Incorrecta123",
        contrasena_hash
    ) is False


def test_hashes_contrasena_diferentes():

    contrasena = "Prueba123"

    hash_1 = generar_hash_contrasena(contrasena)
    hash_2 = generar_hash_contrasena(contrasena)

    assert hash_1 != hash_2

    assert verificar_contrasena(contrasena, hash_1)
    assert verificar_contrasena(contrasena, hash_2)



# Access Token

def test_generar_access_token():

    access_token = generar_access_token(
        id_usuario=1,
        id_rol=1
    )

    assert isinstance(access_token, str)
    assert len(access_token.split(".")) == 3


def test_validar_access_token():

    access_token = generar_access_token(
        id_usuario=1,
        id_rol=1
    )

    payload = validar_access_token(access_token)

    assert payload["sub"] == "1"
    assert payload["id_rol"] == 1
    assert payload["token_type"] == "access"

    assert "jti" in payload
    assert "iat" in payload
    assert "exp" in payload

    assert payload["exp"] > payload["iat"]


def test_access_tokens_diferentes():

    token_1 = generar_access_token(
        id_usuario=1,
        id_rol=1
    )

    token_2 = generar_access_token(
        id_usuario=1,
        id_rol=1
    )

    assert token_1 != token_2


def test_access_token_invalido():

    with pytest.raises(jwt.InvalidTokenError):

        validar_access_token("token_invalido")


def test_access_token_expirado():

    access_token = generar_access_token(
        id_usuario=1,
        id_rol=1
    )

    payload = validar_access_token(access_token)

    fecha_actual = datetime.now(timezone.utc)

    payload["iat"] = fecha_actual - timedelta(hours=2)
    payload["exp"] = fecha_actual - timedelta(hours=1)

    token_expirado = jwt.encode(
        payload,
        security.JWT_SECRET_KEY,
        algorithm="HS256"
    )

    with pytest.raises(jwt.ExpiredSignatureError):

        validar_access_token(token_expirado)


def test_access_token_firma_invalida():

    access_token = generar_access_token(
        id_usuario=1,
        id_rol=1
    )

    payload = validar_access_token(access_token)

    token_invalido = jwt.encode(
        payload,
        "otra-clave-secreta-diferente-para-pruebas-123456",
        algorithm="HS256"
    )

    with pytest.raises(jwt.InvalidSignatureError):

        validar_access_token(token_invalido)



# Refresh Token

def test_generar_refresh_token():

    refresh_token = generar_refresh_token()

    assert isinstance(refresh_token, str)
    assert len(refresh_token) == 86


def test_refresh_tokens_diferentes():

    token_1 = generar_refresh_token()
    token_2 = generar_refresh_token()

    assert token_1 != token_2



# Hash de tokens

def test_generar_hash_token():

    token = generar_refresh_token()

    token_hash = generar_hash_token(token)

    assert token_hash != token
    assert len(token_hash) == 64


def test_hash_token_consistente():

    token = generar_refresh_token()

    hash_1 = generar_hash_token(token)
    hash_2 = generar_hash_token(token)

    assert hash_1 == hash_2


def test_hash_tokens_diferentes():

    token_1 = generar_refresh_token()
    token_2 = generar_refresh_token()

    hash_1 = generar_hash_token(token_1)
    hash_2 = generar_hash_token(token_2)

    assert hash_1 != hash_2



