
import uuid
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.cart import Cart, CartItem
from app.models.dish import Dish
from app.models.restaurant import Restaurant
from app.models.order import Order, OrderItem, OrderConfirmation
from app.models.user import User
from app.security import get_current_user

router = APIRouter(prefix="/api/orders", tags=["Orders"])


class PlaceOrderRequest(BaseModel):
    confirmation_id: str
    high_value_confirmed: bool = False


def get_cart_details(db, cart):
    items = db.query(CartItem).filter(
        CartItem.cart_id == cart.id
    ).all()

    if not items:
        raise HTTPException(400, "Your cart is empty")

    total = 0
    order_items = []
    restaurant_ids = set()

    for item in items:
        dish = db.query(Dish).filter(
            Dish.id == item.dish_id
        ).first()

        if not dish:
            raise HTTPException(
                400,
                f"Dish {item.dish_id} is unavailable"
            )

        restaurant_ids.add(dish.restaurant_id)

        price = float(dish.price)
        subtotal = price * item.quantity
        total += subtotal

        order_items.append({
            "dish_id": dish.id,
            "dish_name": dish.name,
            "price": price,
            "quantity": item.quantity,
            "subtotal": round(subtotal, 2)
        })

    if len(restaurant_ids) != 1:
        raise HTTPException(
            400,
            "Please order dishes from only one restaurant"
        )

    restaurant_id = next(iter(restaurant_ids))

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == restaurant_id
    ).first()

    if not restaurant:
        raise HTTPException(404, "Restaurant not found")

    if not restaurant.is_open:
        raise HTTPException(
            400,
            "Restaurant is currently closed"
        )

    return round(total, 2), order_items, restaurant


@router.post("/preview")
def preview_order(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    cart = db.query(Cart).filter(
        Cart.user_id == user.id,
        Cart.status == "active"
    ).first()

    if not cart:
        raise HTTPException(400, "Your cart is empty")

    total, items, restaurant = get_cart_details(db, cart)

    confirmation_id = str(uuid.uuid4())

    confirmation = OrderConfirmation(
        id=confirmation_id,
        user_id=user.id,
        cart_id=cart.id,
        total=total,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=5),
        used=False
    )

    db.add(confirmation)
    db.commit()

    return {
        "message": "Order preview generated",
        "restaurant": restaurant.name,
        "items": items,
        "total": total,
        "delivery_address": user.address,
        "confirmation_id": confirmation_id,
        "expires_in_minutes": 5,
        "requires_additional_confirmation": total > 2000,
        "instruction": "Please confirm the order before placing it."
    }


@router.post("/place")
def place_order(
    data: PlaceOrderRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    confirmation = db.query(OrderConfirmation).filter(
        OrderConfirmation.id == data.confirmation_id,
        OrderConfirmation.user_id == user.id
    ).first()

    if not confirmation:
        raise HTTPException(404, "Invalid confirmation ID")

    if confirmation.used:
        raise HTTPException(400, "Confirmation ID already used")

    now = datetime.now(timezone.utc)
    expiry = confirmation.expires_at

    if expiry.tzinfo is None:
        expiry = expiry.replace(tzinfo=timezone.utc)

    if now > expiry:
        raise HTTPException(
            400,
            "Confirmation ID has expired. Preview again."
        )

    if confirmation.total > 2000 and not data.high_value_confirmed:
        raise HTTPException(
            400,
            "Order exceeds ₹2,000. Additional confirmation is required."
        )

    cart = db.query(Cart).filter(
        Cart.id == confirmation.cart_id,
        Cart.user_id == user.id,
        Cart.status == "active"
    ).first()

    if not cart:
        raise HTTPException(400, "Cart is no longer available")

    current_total, items, restaurant = get_cart_details(db, cart)

    if round(current_total, 2) != round(confirmation.total, 2):
        raise HTTPException(
            400,
            "Cart total has changed. Please preview your order again."
        )

    new_order = Order(
        id=str(uuid.uuid4()),
        user_id=user.id,
        cart_id=cart.id,
        restaurant_id=restaurant.id,
        total=current_total,
        status="PLACED",
        delivery_address=user.address,
        created_at=now
    )

    db.add(new_order)
    db.flush()

    for item in items:
        db.add(OrderItem(
            order_id=new_order.id,
            dish_id=item["dish_id"],
            dish_name=item["dish_name"],
            unit_price=item["price"],
            quantity=item["quantity"]
        ))

    confirmation.used = True
    cart.status = "ordered"

    db.commit()
    db.refresh(new_order)

    return {
        "message": "Order placed successfully",
        "order_id": new_order.id,
        "restaurant": restaurant.name,
        "total": new_order.total,
        "status": new_order.status
    }
