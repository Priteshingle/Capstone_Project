import os
from datetime import datetime, timezone

from dotenv import load_dotenv
from pymongo.errors import DuplicateKeyError

from app.database.mongodb import connect_to_mongodb
from app.security.password import hash_password

load_dotenv()


def create_admin():

    email = os.getenv("ADMIN_EMAIL")
    password = os.getenv("ADMIN_PASSWORD")

    if not email or not password:
        raise ValueError("ADMIN_EMAIL or ADMIN_PASSWORD missing!")

    if len(password) < 8:
        raise ValueError("Admin password must be at least 8 characters!")

    database = connect_to_mongodb()
    users = database["users"]

    existing_user = users.find_one({
        "email": email.lower()
    })

    if existing_user:
        print("An account with this email already exists.")
        return

    admin = {
        "email": email.lower(),
        "password": hash_password(password),
        "role": "admin",
        "created_at": datetime.now(timezone.utc)
    }

    try:
        users.insert_one(admin)
        print("Admin account created successfully!")

    except DuplicateKeyError:
        print("Admin account already exists!")


if __name__ == "__main__":
    create_admin()