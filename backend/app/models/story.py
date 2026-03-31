from sqlalchemy import BigInteger, Enum, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import ApiProvider, StoryBlockType
from app.models.mixins import TimestampMixin


class Story(TimestampMixin, Base):
    __tablename__ = "stories"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    character_id: Mapped[int] = mapped_column(
        ForeignKey("characters.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    story_prompt: Mapped[str | None] = mapped_column(Text, nullable=True)
    model_provider: Mapped[ApiProvider | None] = mapped_column(
        Enum(ApiProvider, name="api_provider_enum"),
        nullable=True,
    )
    model_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    summary_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    summary_block_cursor: Mapped[int | None] = mapped_column(Integer, nullable=True)

    character: Mapped["Character"] = relationship(back_populates="stories")
    blocks: Mapped[list["StoryBlock"]] = relationship(
        back_populates="story",
        cascade="all, delete-orphan",
        order_by="StoryBlock.order_index",
    )


class StoryBlock(TimestampMixin, Base):
    __tablename__ = "story_blocks"
    __table_args__ = (
        UniqueConstraint("story_id", "order_index", name="uq_story_blocks_story_id_order_index"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    story_id: Mapped[int] = mapped_column(
        ForeignKey("stories.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    block_type: Mapped[StoryBlockType] = mapped_column(
        Enum(StoryBlockType, name="story_block_type_enum"),
        nullable=False,
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False)

    story: Mapped["Story"] = relationship(back_populates="blocks")


from app.models.character import Character  # noqa: E402
