from app.database.mongodb import database

users_collection = database["users"]
documents_collection = database["documents"]
conversations_collection = database["conversations"]
messages_collection = database["messages"]
jobs_collection = database["jobs"]