import os
from azure.cosmos import CosmosClient

COSMOS_ENDPOINT = os.getenv("COSMOS_ENDPOINT", "")
COSMOS_KEY = os.getenv("COSMOS_KEY", "")
DATABASE_NAME = "cloudmart"

PRODUCTS = [
    {
        "id": "1",
        "name": "Wireless Headphones",
        "category": "Electronics",
        "price": 79.99,
        "description": "Noise-cancelling wireless headphones",
        "image_url": "https://via.placeholder.com/150",
        "in_stock": True
    },
    {
        "id": "2",
        "name": "Mechanical Keyboard",
        "category": "Electronics",
        "price": 129.99,
        "description": "RGB mechanical keyboard",
        "image_url": "https://via.placeholder.com/150",
        "in_stock": True
    },
    {
        "id": "3",
        "name": "USB-C Charger",
        "category": "Electronics",
        "price": 29.99,
        "description": "Fast charging USB-C adapter",
        "image_url": "https://via.placeholder.com/150",
        "in_stock": True
    },
    {
        "id": "4",
        "name": "Denim Jacket",
        "category": "Clothing",
        "price": 89.99,
        "description": "Classic blue denim jacket",
        "image_url": "https://via.placeholder.com/150",
        "in_stock": True
    },
    {
        "id": "5",
        "name": "Running Shoes",
        "category": "Clothing",
        "price": 119.99,
        "description": "Comfortable running shoes",
        "image_url": "https://via.placeholder.com/150",
        "in_stock": True
    },
    {
        "id": "6",
        "name": "Cotton T-Shirt",
        "category": "Clothing",
        "price": 24.99,
        "description": "Soft cotton t-shirt",
        "image_url": "https://via.placeholder.com/150",
        "in_stock": True
    },
    {
        "id": "7",
        "name": "Cloud Computing Basics",
        "category": "Books",
        "price": 39.99,
        "description": "Introductory book on cloud computing",
        "image_url": "https://via.placeholder.com/150",
        "in_stock": True
    },
    {
        "id": "8",
        "name": "Python for DevOps",
        "category": "Books",
        "price": 44.99,
        "description": "Python automation and DevOps guide",
        "image_url": "https://via.placeholder.com/150",
        "in_stock": True
    }
]

def seed_products():
    client = CosmosClient(COSMOS_ENDPOINT, COSMOS_KEY)
    database = client.get_database_client(DATABASE_NAME)
    container = database.get_container_client("products")

    for product in PRODUCTS:
        container.upsert_item(product)
        print(f"Inserted: {product['name']}")

if __name__ == "__main__":
    seed_products()
