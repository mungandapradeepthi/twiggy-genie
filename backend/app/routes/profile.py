
from fastapi import APIRouter, Depends

from app.models.user import User
from app.security import get_current_user

router = APIRouter(prefix="/api/profile", tags=["Profile"])


@router.get("/me")
def get_profile(user: User = Depends(get_current_user)):
    return {
        "user_id": user.id,
        "diet": user.diet,
        "allergens": user.allergens,
        "city": user.city,
        "budget": user.budget,
        "address": user.address
    }
