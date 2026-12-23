
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from bson import ObjectId

from app.security.token import verify_access_token


security = HTTPBearer()


def get_current_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):

    token = credentials.credentials

    try:
        payload = verify_access_token(token)

        user_id = payload["sub"]

        if not ObjectId.is_valid(user_id):
            raise ValueError("Invalid user ID")

        database = request.app.state.database

        user = database["users"].find_one({
            "_id": ObjectId(user_id)
        })

        if not user:
            raise ValueError("User not found")

        return {
            "user_id": str(user["_id"]),
            "email": user["email"],
            "role": user["role"]
        }

    except ValueError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired authentication token",
            headers={"WWW-Authenticate": "Bearer"}
        )



def get_current_admin(
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required!"
        )

    return current_user