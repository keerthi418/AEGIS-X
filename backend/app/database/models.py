
from datetime import datetime, timezone

from sqlalchemy import (
    Integer,
    String,
    Boolean,
    DateTime,
    ForeignKey,
    Text
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base


def utc_now():
    return datetime.now(timezone.utc)


# =====================================
# USER TABLE
# =====================================

class User(Base):

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    username: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(120),
        unique=True,
        nullable=False
    )

    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    role: Mapped[str] = mapped_column(
        String(20),
        default="analyst"
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now
    )


# =====================================
# DEVICE TABLE
# =====================================

class Device(Base):

    __tablename__ = "devices"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    hostname: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    ip_address: Mapped[str] = mapped_column(
        String(45),
        nullable=False
    )

    operating_system: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    device_type: Mapped[str] = mapped_column(
        String(50),
        default="Endpoint"
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="offline"
    )

    agent_installed: Mapped[bool] = mapped_column(
        Boolean,
        default=False
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    registered_by: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now
    )

    last_seen: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    owner = relationship("User")
