from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


from app.models import (  # noqa: F401,E402
    audit_event,
    control,
    evidence,
    refresh_token,
    risk,
    task,
    user,
)
