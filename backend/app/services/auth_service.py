from sqlalchemy.exc import IntegrityError

from app.core.security import create_access_token, hash_password, verify_password
from app.models import User
from app.repositories.user_repository import UserRepository

# Usado quando o e-mail não existe, para o login demorar o mesmo tempo nos dois casos
_DUMMY_HASH = hash_password("senha-que-ninguem-usa")


class EmailAlreadyRegistered(Exception):
    pass


class InvalidCredentials(Exception):
    pass


class AuthService:
    def __init__(self, users: UserRepository):
        self.users = users

    def register(self, email: str, password: str) -> User:
        if self.users.get_by_email(email):
            raise EmailAlreadyRegistered
        try:
            return self.users.create(email, hash_password(password))
        except IntegrityError as exc:  # dois cadastros simultâneos com o mesmo e-mail
            raise EmailAlreadyRegistered from exc

    def login(self, email: str, password: str) -> str:
        user = self.users.get_by_email(email)
        password_ok = verify_password(password, user.password_hash if user else _DUMMY_HASH)
        if not user or not password_ok:
            raise InvalidCredentials
        return create_access_token(user.id)
