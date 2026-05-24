from fastapi import APIRouter, Depends, HTTPException
from app.dependencies import get_current_user, get_storage
from app.schemas import User
from app.storage import TaskStorage

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/me", response_model=User)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user

@router.get("/{user_id}", response_model=dict)
def get_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    return {"user_id": user_id, "message": "User info placeholder"}