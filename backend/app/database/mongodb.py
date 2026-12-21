from pymongo import AsyncMongoClient
from app.core.config import settings



client = AsyncMongoClient(
    settings.MONGODB_URL

)


database = client[settings.DATABASE_NAME]

async def connect_mongodb():

    await client.admin.command("ping")

    print("MongoDB connected successfully!")


async def close_mongodb():
    await client.close()
    print("MongoDB Connection closed")



def get_collection(collection_name: str):

    return database[collection_name]