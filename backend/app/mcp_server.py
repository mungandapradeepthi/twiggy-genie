
import hashlib

from mcp.server.fastmcp import FastMCP, Context
from sqlalchemy import or_

from app.database import SessionLocal
from app.models.user import User
from app.models.restaurant import Restaurant
from app.models.dish import Dish


mcp = FastMCP("Twiggy Genie")


# -------------------------------
# AUTHENTICATION
# -------------------------------

def get_authenticated_user(ctx: Context, db):
    request = ctx.request_context.request
    token = request.headers.get("authorization")

    if not token or not token.lower().startswith("bearer "):
        raise ValueError("Bearer token required")

    token = token.split(" ", 1)[1].strip()
    token_hash = hashlib.sha256(token.encode()).hexdigest()

    user = db.query(User).filter(
        User.token_hash == token_hash
    ).first()

    if not user:
        raise ValueError("Invalid or expired bearer token")

    return user


# -------------------------------
# TOOL 1: SEARCH RESTAURANTS
# -------------------------------

@mcp.tool()
def search_restaurants(
    ctx: Context,
    city: str = "",
    cuisine: str = "",
    min_rating: float = 0,
):
    """Search restaurants by city, cuisine and minimum rating."""

    db = SessionLocal()

    try:
        get_authenticated_user(ctx, db)

        query = db.query(Restaurant)

        if city:
            query = query.filter(
                Restaurant.city.ilike(f"%{city}%")
            )

        if cuisine:
            query = query.filter(
                Restaurant.cuisine.ilike(f"%{cuisine}%")
            )

        if min_rating:
            query = query.filter(
                Restaurant.rating >= min_rating
            )

        restaurants = query.all()

        return [
            {
                "id": r.id,
                "name": r.name,
                "cuisine": r.cuisine,
                "city": r.city,
                "rating": r.rating,
                "is_open": r.is_open,
            }
            for r in restaurants
        ]

    finally:
        db.close()


# -------------------------------
# TOOL 2: GET MENU
# -------------------------------

@mcp.tool()
def get_menu(
    ctx: Context,
    restaurant_id: str,
):
    """Get all available dishes for a restaurant."""

    db = SessionLocal()

    try:
        get_authenticated_user(ctx, db)

        restaurant = db.query(Restaurant).filter(
            Restaurant.id == restaurant_id
        ).first()

        if not restaurant:
            raise ValueError("Restaurant not found")

        dishes = db.query(Dish).filter(
            Dish.restaurant_id == restaurant_id
        ).all()

        return {
            "restaurant": restaurant.name,
            "is_open": restaurant.is_open,
            "menu": [
                {
                    "dish_id": d.id,
                    "name": d.name,
                    "diet_type": d.diet_type,
                    "price": d.price,
                    "rating": d.rating,
                    "prep_minutes": d.prep_minutes,
                    "allergens": d.allergens,
                }
                for d in dishes
            ]
        }

    finally:
        db.close()


# -------------------------------
# START MCP SERVER
# -------------------------------
if __name__ == "__main__":
    mcp.settings.host = "127.0.0.1"
    mcp.settings.port = 8001
    mcp.run(transport="streamable-http")
