from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.models.users import User


class Doctor(Base):
    __tablename__ = "doctors"
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    department_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), unique=True, nullable=False
    )
    specialization: Mapped[str] = mapped_column(String(100), nullable=False)
    license_no: Mapped[str] = mapped_column(String(12), nullable=False)

    user: Mapped[User | None] = relationship(
        back_populates="doctor", uselist=False, cascade="all,delete-orphan"
    )
