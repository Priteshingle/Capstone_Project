
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Request
from pymongo.errors import DuplicateKeyError

from app.schemas.main_schemas import UserRegister, UserResponse
from app.security.password import hash_password
from app.schemas.main_schemas import UserLogin
from app.security.password import verify_password
from app.security.token import create_access_token

from app.schemas.main_schemas import ChangePasswordRequest
from app.security.dependencies import get_current_user

from bson import ObjectId
from fastapi import Depends




router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse)
def register_user(
    user: UserRegister,
    request: Request
):

    database = request.app.state.database
    users_collection = database["users"]

    email = str(user.email).lower()

    hashed_password = hash_password(user.password)

    
    user_data = {
        "email": email,
        "password": hashed_password,
        "role": "user",
        "created_at": datetime.now(timezone.utc)
    }

    try:
        result = users_collection.insert_one(user_data)

    except DuplicateKeyError:
        raise HTTPException(
            status_code=409,
            detail="User with this email already exists!"
        )

    return UserResponse(
        user_id=str(result.inserted_id),
        email=email,
        role="user"
    )




@router.post("/login")
def login_user(
    user: UserLogin,
    request: Request
):

    database = request.app.state.database
    users_collection = database["users"]

    email = str(user.email).lower()

    
    existing_user = users_collection.find_one({
        "email": email
    })

    if not existing_user:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password!"
        )

    
    if not verify_password(
        user.password,
        existing_user["password"]
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password!"
        )

    
    access_token = create_access_token({
        "sub": str(existing_user["_id"]),
        "role": existing_user["role"]
    })

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }




# ----------------------------------
# Change Password (Admin + Employee)
# ----------------------------------

@router.patch("/change-password")
def change_password(
    password_data: ChangePasswordRequest,
    request: Request,
    current_user: dict = Depends(get_current_user)
):

    database = request.app.state.database
    users_collection = database["users"]

    # Find authenticated user
    existing_user = users_collection.find_one({
        "_id": ObjectId(current_user["user_id"])
    })

    if not existing_user:
        raise HTTPException(
            status_code=404,
            detail="User not found!"
        )

    # Verify current password
    if not verify_password(
        password_data.current_password,
        existing_user["password"]
    ):
        raise HTTPException(
            status_code=400,
            detail="Current password is incorrect!"
        )

    # Hash new password
    hashed_password = hash_password(
        password_data.new_password
    )

    # Update password in MongoDB
    users_collection.update_one(
        {"_id": existing_user["_id"]},
        {
            "$set": {
                "password": hashed_password,
                "password_updated_at": datetime.now(timezone.utc)
            }
        }
    )

    return {
        "message": "Password changed successfully!"
    }
