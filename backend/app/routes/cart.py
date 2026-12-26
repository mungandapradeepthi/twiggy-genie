
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.cart import Cart, CartItem
from app.models.dish import Dish
from app.models.user import User
from app.security import get_current_user

router = APIRouter(prefix="/api/cart", tags=["Shopping Cart"])


class AddItem(BaseModel):
    dish_id: str
    quantity: int = Field(default=1, ge=1)


def get_active_cart(db, user_id):
    cart = db.query(Cart).filter(
        Cart.user_id == user_id,
        Cart.status == "active"
    ).first()

    if not cart:
        cart = Cart(user_id=user_id)
        db.add(cart)
        db.commit()
        db.refresh(cart)

    return cart


@router.post("/items")
def add_to_cart(
    data: AddItem,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    dish = db.query(Dish).filter(Dish.id == data.dish_id).first()

    if not dish:
        raise HTTPException(404, "Dish not found")

    # Diet restrictions
    dish_type = (dish.diet_type or "").lower().strip()
    user_diet = (user.diet or "").lower().strip()

    if user_diet == "veg" and dish_type != "veg":
        raise HTTPException(400, "Only vegetarian dishes are allowed")

    if user_diet == "jain" and dish_type != "jain":
        raise HTTPException(400, "Only Jain dishes are allowed")

    if user_diet == "eggetarian" and dish_type == "nonveg":
        raise HTTPException(400, "Non-vegetarian dishes are not allowed")

    # Allergen restrictions
    dish_allergens = getattr(dish, "allergens", []) or []

    if isinstance(dish_allergens, str):
        dish_allergens = [
            x.strip() for x in dish_allergens.split(",") if x.strip()
        ]

    user_allergens = {
        str(a).lower().strip() for a in (user.allergens or [])
    }

    dish_allergen_set = {
        str(a).lower().strip() for a in dish_allergens
    }

    conflicts = user_allergens.intersection(dish_allergen_set)

    if conflicts:
        raise HTTPException(
            400,
            f"Dish contains your restricted allergen(s): {', '.join(sorted(conflicts))}"
        )

    # Get user's active cart
    cart = get_active_cart(db, user.id)

    item = db.query(CartItem).filter(
        CartItem.cart_id == cart.id,
        CartItem.dish_id == dish.id
    ).first()

    if item:
        item.quantity += data.quantity
    else:
        item = CartItem(
            cart_id=cart.id,
            dish_id=dish.id,
            quantity=data.quantity
        )
        db.add(item)

    db.commit()
    db.refresh(item)

    return {
        "message": "Dish added to cart",
        "dish": dish.name,
        "quantity": item.quantity
    }


@router.get("")
def view_cart(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    cart = get_active_cart(db, user.id)

    items = db.query(CartItem).filter(
        CartItem.cart_id == cart.id
    ).all()

    result = []
    total = 0

    for item in items:
        dish = db.query(Dish).filter(
            Dish.id == item.dish_id
        ).first()

        if dish:
            subtotal = float(dish.price) * item.quantity
            total += subtotal

            result.append({
                "dish_id": dish.id,
                "name": dish.name,
                "price": float(dish.price),
                "quantity": item.quantity,
                "subtotal": round(subtotal, 2)
            })

    return {
        "cart_id": cart.id,
        "items": result,
        "total": round(total, 2)
    }


@router.delete("/items/{dish_id}")
def remove_from_cart(
    dish_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    cart = get_active_cart(db, user.id)

    item = db.query(CartItem).filter(
        CartItem.cart_id == cart.id,
        CartItem.dish_id == dish_id
    ).first()

    if not item:
        raise HTTPException(404, "Item not found in your cart")

    db.delete(item)
    db.commit()

    return {
        "message": "Item removed from cart",
        "dish_id": dish_id
    }
