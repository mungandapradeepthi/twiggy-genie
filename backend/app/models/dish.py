from sqlalchemy import Boolean, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

class Dish(Base):
    __tablename__ = "dishes"

    id: Mapped[str] = mapped_column(String(100), primary_key=True)
    restaurant_id: Mapped[str] = mapped_column(ForeignKey("restaurants.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(255), index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    cuisine: Mapped[str | None] = mapped_column(String(255), nullable=True)
    category: Mapped[str | None] = mapped_column(String(120), nullable=True)
    diet_type: Mapped[str | None] = mapped_column(String(40), nullable=True, index=True)
    is_vegetarian: Mapped[bool | None] = mapped_column(Boolean, nullable=True, index=True)
    is_jain: Mapped[bool | None] = mapped_column(Boolean, nullable=True, index=True)
    spice_level: Mapped[str | None] = mapped_column(String(40), nullable=True, index=True)
    allergens: Mapped[str | None] = mapped_column(Text, nullable=True)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    prep_time_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    rating: Mapped[float | None] = mapped_column(Float, nullable=True)

    restaurant = relationship("Restaurant", back_populates="dishes")
