from app.database.collections import (
    users_collection,
    documents_collection,
    conversations_collection,
    messages_collection,
    jobs_collection,
)


async def create_indexes():

   
    await users_collection.create_index(
        "email",
        unique=True
    )
    await documents_collection.create_index("user_id")
    await documents_collection.create_index("status")
    await documents_collection.create_index("created_at")

    
    await conversations_collection.create_index("user_id")
    await conversations_collection.create_index("created_at")

 
    await messages_collection.create_index("conversation_id")
    await messages_collection.create_index("created_at")


    await jobs_collection.create_index("document_id")
    await jobs_collection.create_index("status")

    print("MongoDB indexes created successfully!")

    