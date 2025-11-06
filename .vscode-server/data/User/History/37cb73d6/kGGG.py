from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Date, Numeric, Text

class Base(DeclarativeBase):
    """Classe de base pour tous les modèles SQLAlchemy"""
    pass

class Deal(Base):
    __tablename__ = "deals"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    deal_date: Mapped[Date | None]

    target_company: Mapped[str] = mapped_column(Text, nullable=False)
    sector: Mapped[str | None]
    buyer_investor: Mapped[str | None]
    deal_type: Mapped[str | None]
    advisors: Mapped[str | None]

    revenue_ca: Mapped[float | None] = mapped_column(Numeric(20, 2))
    valuation:  Mapped[float | None] = mapped_column(Numeric(20, 2))
    amount:     Mapped[float | None] = mapped_column(Numeric(20, 2))
    currency:   Mapped[str | None]
