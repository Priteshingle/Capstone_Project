
import os

from datetime import datetime, timedelta, timezone
from jose import jwt
from dotenv import load_dotenv
from jose import JWTError

load_dotenv()


JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")


JWT_ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "30")
)


if not JWT_SECRET_KEY:
    raise ValueError("JWT_SECRET_KEY not found in .env!")



def create_access_token(data: dict) -> str:
    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=JWT_ACCESS_TOKEN_EXPIRE_MINUTES
    )


    to_encode.update({
        "exp": expire
    })


    token = jwt.encode(
        to_encode,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )

    return token







def verify_access_token(token: str) -> dict:

    

    try:
        payload = jwt.decode(
            token,
            JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM]
        )

        user_id = payload.get("sub")

        if not user_id:
            raise ValueError("Invalid token payload!")

        return payload

    except JWTError:
        raise ValueError("Invalid or expired access token!")
