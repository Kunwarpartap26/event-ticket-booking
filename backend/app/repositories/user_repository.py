from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.user import User


class EmailAlreadyRegistered(Exception):
    pass


class UserRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_by_email(self, email: str) -> User | None:
        return self.session.scalar(select(User).where(User.email == email))

    def add(self, user: User) -> User:
        self.session.add(user)
        try:
            self.session.commit()
        except IntegrityError as error:  # two sign-ups at the same moment
            self.session.rollback()
            raise EmailAlreadyRegistered from error
        return user

    def get_by_id(self, user_id: int) -> User | None:
        return self.session.get(User, user_id)
