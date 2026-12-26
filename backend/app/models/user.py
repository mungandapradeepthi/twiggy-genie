
from sqlalchemy import Column, String, Float, JSON
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True)
    token_hash = Column(String(64), unique=True, nullable=False)
    diet = Column(String(20), nullable=False)
    allergens = Column(JSON, nullable=False, default=list)
    city = Column(String(100), nullable=False)
    budget = Column(Float, nullable=False)
    address = Column(String(255), nullable=True)
