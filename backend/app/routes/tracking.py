
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.order import Order, OrderItem
from app.models.restaurant import Restaurant
from app.models.user import User
from app.security import get_current_user

router = APIRouter(prefix="/api/orders", tags=["Order Tracking"])

STATUSES = [
    "PLACED",
    "ACCEPTED",
    "PREPARING",
    "OUT_FOR_DELIVERY",
    "DELIVERED"
]


def get_user_order(order_id, user, db):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == user.id
    ).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    return order


@router.get("/{order_id}/track")
def track_order(
    order_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    order = get_user_order(order_id, user, db)

    restaurant = None
    if order.restaurant_id:
        restaurant = db.query(Restaurant).filter(
            Restaurant.id == order.restaurant_id
        ).first()

    return {
        "order_id": order.id,
        "restaurant": restaurant.name if restaurant else None,
        "total": order.total,
        "status": order.status,
        "created_at": order.created_at,
        "remaining_steps": (
            STATUSES[STATUSES.index(order.status) + 1:]
            if order.status in STATUSES else []
        )
    }


@router.post("/{order_id}/simulate")
def simulate_order(
    order_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    order = get_user_order(order_id, user, db)

    if order.status not in STATUSES:
        raise HTTPException(status_code=400, detail="Order cannot be progressed")

    current_index = STATUSES.index(order.status)

    if current_index < len(STATUSES) - 1:
        order.status = STATUSES[current_index + 1]
        db.commit()
        db.refresh(order)

    return {
        "order_id": order.id,
        "status": order.status,
        "message": "Order status updated successfully"
    }


@router.post("/{order_id}/cancel")
def cancel_order(
    order_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    order = get_user_order(order_id, user, db)

    if order.status in ["OUT_FOR_DELIVERY", "DELIVERED", "CANCELLED"]:
        raise HTTPException(
            status_code=400,
            detail="This order cannot be cancelled"
        )

    order.status = "CANCELLED"
    db.commit()
    db.refresh(order)

    return {
        "order_id": order.id,
        "status": order.status,
        "message": "Order cancelled successfully"
    }


@router.get("/{order_id}")
def get_order_details(
    order_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    order = get_user_order(order_id, user, db)

    items = db.query(OrderItem).filter(
        OrderItem.order_id == order.id
    ).all()

    return {
        "order_id": order.id,
        "status": order.status,
        "total": order.total,
        "delivery_address": order.delivery_address,
        "items": [
            {
                "dish_id": item.dish_id,
                "dish_name": item.dish_name,
                "unit_price": item.unit_price,
                "quantity": item.quantity
            }
            for item in items
        ]
    }
