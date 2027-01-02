from datetime import datetime, timezone
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import DateTime, ForeignKey, Integer, JSON, String, Text
from db.base import Base


class NotebookCell(Base):
    __tablename__ = "notebook_cells"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    workspace_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("workspaces.id"), nullable=False, index=True
    )
    cell_type: Mapped[str] = mapped_column(String(16), nullable=False)  # "text" or "code"
    content: Mapped[str] = mapped_column(Text, default="", nullable=False)
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    workspace = relationship("Workspace", back_populates="cells")
    results = relationship(
        "CellResult",
        back_populates="cell",
        order_by="CellResult.created_at.desc()",
        cascade="all, delete-orphan",
    )


class CellResult(Base):
    __tablename__ = "cell_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    cell_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("notebook_cells.id"), nullable=False, index=True
    )
    version_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    status: Mapped[str] = mapped_column(String(16), nullable=False)  # "success" | "error"
    output_type: Mapped[str] = mapped_column(String(16), nullable=False)  # "table" | "number" | "text" | "error"
    output_data: Mapped[dict | list | str | int | float | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    cell = relationship("NotebookCell", back_populates="results")