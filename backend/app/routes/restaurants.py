from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_, select
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.restaurant import Restaurant
from app.models.dish import Dish

router = APIRouter(prefix="/api/restaurants", tags=["Restaurants"])

@router.get("")
def list_restaurants(city: str | None = None, cuisine: str | None = None,
                    min_rating: float | None = Query(default=None, ge=0, le=5),
                    db: Session = Depends(get_db)):
    stmt = select(Restaurant)
    if city:
        stmt = stmt.where(Restaurant.city.ilike(f"%{city}%"))
    if cuisine:
        stmt = stmt.where(Restaurant.cuisine.ilike(f"%{cuisine}%"))
    if min_rating is not None:
        stmt = stmt.where(Restaurant.rating >= min_rating)
    rows = db.scalars(stmt.order_by(Restaurant.name)).all()
    return [{"id": r.id, "name": r.name, "description": r.description,
             "cuisine": r.cuisine, "city": r.city, "address": r.address,
             "rating": r.rating, "is_open": r.is_open} for r in rows]

@router.get("/{restaurant_id}/menu")
def get_menu(restaurant_id: str, db: Session = Depends(get_db)):
    restaurant = db.get(Restaurant, restaurant_id)
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    dishes = db.scalars(select(Dish).where(Dish.restaurant_id == restaurant_id).order_by(Dish.name)).all()
    return {"restaurant": {"id": restaurant.id, "name": restaurant.name},
            "dishes": [{"id": d.id, "name": d.name, "description": d.description,
                        "price": d.price, "diet_type": d.diet_type,
                        "is_vegetarian": d.is_vegetarian, "is_jain": d.is_jain,
                        "spice_level": d.spice_level, "allergens": d.allergens,
                        "prep_time_minutes": d.prep_time_minutes, "rating": d.rating}
                       for d in dishes]}
