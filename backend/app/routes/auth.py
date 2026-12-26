
import secrets
import hashlib
import uuid

from typing import Literal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User

router = APIRouter(prefix="/api", tags=["Authentication"])


class EvalProfile(BaseModel):
    diet: Literal["veg", "jain", "eggetarian", "nonveg"]
    allergens: list[str] = Field(default_factory=list)
    city: str
    budget: float = Field(gt=0)


@router.post("/eval/token")
def create_eval_token(profile: EvalProfile, db: Session = Depends(get_db)):
    token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(token.encode()).hexdigest()

    user = User(
        id=str(uuid.uuid4()),
        token_hash=token_hash,
        diet=profile.diet,
        allergens=profile.allergens,
        city=profile.city,
        budget=profile.budget
    )

    try:
        db.add(user)
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Could not create user")

    return {"token": token}
