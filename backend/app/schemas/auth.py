from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.schemas.types import BrasiliaDatetime


class Credentials(BaseModel):
    email: EmailStr = Field(examples=["ana@example.com"])
    password: str = Field(examples=["senha-segura-123"])

    @field_validator("email", "password")
    @classmethod
    def only_ascii(cls, value: str) -> str:
        # ASCII visível: do espaço (32) ao til (126), sempre 1 byte por caractere
        if not all(" " <= char <= "~" for char in value):
            raise ValueError(
                "Não use acentos, emojis ou outros caracteres especiais fora do padrão"
            )
        return value

    @field_validator("email")
    @classmethod
    def lowercase_email(cls, value: str) -> str:
        return value.lower()

    @field_validator("password")
    @classmethod
    def password_fits_bcrypt(cls, value: str) -> str:
        # o bcrypt só considera 72 bytes; em ASCII, são 72 caracteres
        if len(value) > 72:
            raise ValueError("A senha deve ter no máximo 72 caracteres")
        return value


class RegisterRequest(Credentials):
    password: str = Field(min_length=8, examples=["senha-segura-123"])


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    created_at: BrasiliaDatetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = Field(description="Validade do token, em segundos")
