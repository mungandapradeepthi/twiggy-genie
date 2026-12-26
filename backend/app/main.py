# from fastapi import FastAPI
# from sqlalchemy import text
# from app.database import Base, engine, settings
# from app import models  # registers SQLAlchemy models
# from app.routes.restaurants import router as restaurants_router

# Base.metadata.create_all(bind=engine)
# app = FastAPI(title=settings.app_name, version="0.1.0")
# app.include_router(restaurants_router)

# @app.get("/", tags=["Health"])
# def root():
#     return {"message": "Welcome to Twiggy Genie API", "docs": "/docs"}

# @app.get("/health", tags=["Health"])
# def health():
#     with engine.connect() as connection:
#         connection.execute(text("SELECT 1"))
#     return {"status": "ok", "database": "connected"}



from fastapi import FastAPI
from sqlalchemy import text
from app.routes.profile import router as profile_router
from app.models.cart import Cart, CartItem
from app.routes.cart import router as cart_router


from app.database import Base, engine, settings
from app import models
from app.models.user import User
from app.routes.restaurants import router as restaurants_router
from app.routes.auth import router as auth_router
from app.models.order import Order, OrderItem, OrderConfirmation
from app.routes.orders import router as orders_router
from app.routes.tracking import router as tracking_router


Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name, version="0.2.0")

app.include_router(restaurants_router)
app.include_router(auth_router)
app.include_router(profile_router)
app.include_router(cart_router)
app.include_router(orders_router)
app.include_router(tracking_router)

@app.get("/", tags=["Health"])
def root():
    return {"message": "Welcome to Twiggy Genie API", "docs": "/docs"}


@app.get("/health", tags=["Health"])
def health():
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}
