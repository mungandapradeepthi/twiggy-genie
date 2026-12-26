# from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey
# from app.database import Base


# class OrderConfirmation(Base):
#     __tablename__ = "order_confirmations"

#     id = Column(String, primary_key=True)
#     user_id = Column(String, ForeignKey("users.id"), nullable=False)
#     cart_id = Column(Integer, ForeignKey("carts.id"), nullable=False)
#     total = Column(Float, nullable=False)
#     expires_at = Column(DateTime(timezone=True), nullable=False)
#     used = Column(Boolean, default=False)


# class Order(Base):
#     __tablename__ = "orders"

#     id = Column(String, primary_key=True)
#     user_id = Column(String, ForeignKey("users.id"), nullable=False)
#     cart_id = Column(Integer, ForeignKey("carts.id"), nullable=False)
#     total = Column(Float, nullable=False)
#     status = Column(String(30), default="PLACED")
#     delivery_address = Column(String(255), nullable=True)
#     created_at = Column(DateTime(timezone=True), nullable=False)


# class OrderItem(Base):
#     __tablename__ = "order_items"

#     id = Column(Integer, primary_key=True, index=True)
#     order_id = Column(String, ForeignKey("orders.id"), nullable=False)
#     dish_id = Column(String, ForeignKey("dishes.id"), nullable=False)
#     dish_name = Column(String(255), nullable=False)
#     unit_price = Column(Float, nullable=False)
#     quantity = Column(Integer, nullable=False)




from sqlalchemy import (
    Column,
    String,
    Integer,
    Float,
    Boolean,
    DateTime,
    ForeignKey
)
from app.database import Base


class OrderConfirmation(Base):
    __tablename__ = "order_confirmations"

    id = Column(String, primary_key=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    cart_id = Column(Integer, ForeignKey("carts.id"), nullable=False)
    total = Column(Float, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    used = Column(Boolean, default=False)


class Order(Base):
    __tablename__ = "orders"

    id = Column(String, primary_key=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    cart_id = Column(Integer, ForeignKey("carts.id"), nullable=False)

    restaurant_id = Column(
        String,
        ForeignKey("restaurants.id"),
        nullable=True
    )

    total = Column(Float, nullable=False)
    status = Column(String(30), default="PLACED")
    delivery_address = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False)


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(String, ForeignKey("orders.id"), nullable=False)
    dish_id = Column(String, ForeignKey("dishes.id"), nullable=False)
    dish_name = Column(String(255), nullable=False)
    unit_price = Column(Float, nullable=False)
    quantity = Column(Integer, nullable=False)
