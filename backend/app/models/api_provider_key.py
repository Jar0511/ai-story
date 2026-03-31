from datetime import datetime

from sqlalchemy import BigInteger, Boolean, DateTime, Enum, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.enums import ApiProvider
from app.models.mixins import TimestampMixin


class ApiProviderKey(TimestampMixin, Base):
    __tablename__ = "api_provider_keys"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    provider: Mapped[ApiProvider] = mapped_column(
        Enum(ApiProvider, name="api_provider_enum"),
        unique=True,
        nullable=False,
    )
    encrypted_key: Mapped[str] = mapped_column(Text, nullable=False)
    is_valid: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="false")
    last_validated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
