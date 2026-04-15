import os
from azure.cosmos import CosmosClient

COSMOS_ENDPOINT = os.getenv("COSMOS_ENDPOINT", "")
COSMOS_KEY = os.getenv("COSMOS_KEY", "")
DATABASE_NAME = "cloudmart"

client = None
database = None
products_container = None
cart_container = None
orders_container = None

def init_db():
    global client, database, products_container, cart_container, orders_container

    if not COSMOS_ENDPOINT or not COSMOS_KEY:
        print("WARNING: Cosmos DB environment variables are missing.")
        return False

    try:
        client = CosmosClient(COSMOS_ENDPOINT, COSMOS_KEY)
        database = client.get_database_client(DATABASE_NAME)
        products_container = database.get_container_client("products")
        cart_container = database.get_container_client("cart")
        orders_container = database.get_container_client("orders")
        database.read()
        print("Connected to Cosmos DB successfully.")
        return True
    except Exception as e:
        print(f"Database connection failed: {e}")
        return False

def is_connected():
    if not database:
        return False
    try:
        database.read()
        return True
    except Exception:
        return False
