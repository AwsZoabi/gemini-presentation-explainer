from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db.database import Base
from shared_paths import OUTPUTS_DIR, UPLOADS_DIR


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)

    uploads: Mapped[list["Upload"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"User(id={self.id}, email={self.email})"


class Upload(Base):
    __tablename__ = "uploads"

    id: Mapped[int] = mapped_column(primary_key=True)

    uid: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True, native_uuid=False),
        unique=True,
        nullable=False,
        default=uuid.uuid4,
    )

    filename: Mapped[str] = mapped_column(String(255), nullable=False)

    upload_time: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )

    finish_time: Mapped[Optional[datetime]] = mapped_column(
        DateTime,
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="pending",
    )

    error_message: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )

    user_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=True,
    )

    user: Mapped[Optional[User]] = relationship(
        back_populates="uploads",
    )

    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'processing', 'done', 'failed')",
            name="valid_upload_status",
        ),
    )

    @property
    def upload_path(self):
        return UPLOADS_DIR / f"{self.uid}.pptx"

    @property
    def output_path(self):
        return OUTPUTS_DIR / f"{self.uid}.json"

    def mark_processing(self):
        self.status = "processing"

    def mark_done(self):
        self.status = "done"
        self.finish_time = datetime.utcnow()
        self.error_message = None

    def mark_failed(self, message: str):
        self.status = "failed"
        self.finish_time = datetime.utcnow()
        self.error_message = message

    def __repr__(self) -> str:
        return f"Upload(id={self.id}, uid={self.uid}, filename={self.filename}, status={self.status})"