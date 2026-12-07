from pydantic import BaseModel


class LoginDao(BaseModel):

    correo: str = ""

    contrasena: str = ""


class RefreshTokenDao(BaseModel):

    refresh_token: str = ""


class LoginDto(BaseModel):

    id_usuario: int

    nombre: str

    correo: str

    id_rol: int

    rol: str

    access_token: str

    refresh_token: str

    token_type: str = "bearer"

    expires_in: int


class LogoutDao(BaseModel):

    refresh_token: str = ""