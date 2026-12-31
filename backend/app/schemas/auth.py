from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class Credentials(BaseModel):
    email: EmailStr = Field(examples=["user@email.com"])
    password: str = Field(examples=["senha123"])

    @field_validator("email", "password")
    @classmethod
    def only_ascii(cls, value: str) -> str:
        if not all(" " <= char <= "~" for char in value):
            raise ValueError(
                "Não use acentos ou emojis"
            )
        return value

    @field_validator("email")
    @classmethod
    def lowercase_email(cls, value: str) -> str:
        return value.lower()

    @field_validator("password")
    @classmethod
    def password_fits_bcrypt(cls, value: str) -> str:
        if len(value) > 72:
            raise ValueError("A senha deve ter no máximo 72 caracteres")
        return value


class RegisterRequest(Credentials):
    password: str = Field(min_length=8, examples=["senha123"])


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = Field(description="Validade do token, em segundos")
