import uuid
from datetime import datetime, timezone
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse
import app.database as db
from app.models import CartItemRequest, HealthResponse

app = FastAPI(title="CloudMart API", version="1.0.0")

DEMO_USER = "demo-user"

@app.on_event("startup")
async def startup_event():
    db.init_db()

@app.get("/health", response_model=HealthResponse)
async def health_check():
    connected = db.is_connected()
    return {
        "status": "healthy" if connected else "degraded",
        "database": "connected" if connected else "disconnected",
        "cosmos_endpoint": db.COSMOS_ENDPOINT if db.COSMOS_ENDPOINT else "not configured",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

@app.get("/", response_class=HTMLResponse)
async def home():
    return """
    <html>
      <head><title>CloudMart</title></head>
      <body>
        <h1>Welcome to CloudMart</h1>
        <p>Your FastAPI app is running.</p>
      </body>
    </html>
    """

@app.get("/api/v1/products")
async def list_products(category: Optional[str] = Query(None)):
    try:
        if category:
            query = "SELECT * FROM c WHERE c.category = @category"
            parameters = [{"name": "@category", "value": category}]
            items = list(db.products_container.query_items(
                query=query,
                parameters=parameters,
                enable_cross_partition_query=True
            ))
        else:
            items = list(db.products_container.query_items(
                query="SELECT * FROM c",
                enable_cross_partition_query=True
            ))
        return [{k: v for k, v in item.items() if not k.startswith("_")} for item in items]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/products/{product_id}")
async def get_product(product_id: str):
    try:
        query = "SELECT * FROM c WHERE c.id = @id"
        parameters = [{"name": "@id", "value": product_id}]
        items = list(db.products_container.query_items(
            query=query,
            parameters=parameters,
            enable_cross_partition_query=True
        ))
        if not items:
            raise HTTPException(status_code=404, detail="Product not found")
        item = items[0]
        return {k: v for k, v in item.items() if not k.startswith("_")}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/categories")
async def list_categories():
    try:
        items = list(db.products_container.query_items(
            query="SELECT DISTINCT c.category FROM c",
            enable_cross_partition_query=True
        ))
        return sorted([item["category"] for item in items])
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/cart")
async def get_cart():
    try:
        query = "SELECT * FROM c WHERE c.user_id = @user_id"
        parameters = [{"name": "@user_id", "value": DEMO_USER}]
        items = list(db.cart_container.query_items(
            query=query,
            parameters=parameters,
            enable_cross_partition_query=True
        ))
        return [{k: v for k, v in item.items() if not k.startswith("_")} for item in items]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/cart/items")
async def add_to_cart(item: CartItemRequest):
    try:
        query = "SELECT * FROM c WHERE c.id = @id"
        parameters = [{"name": "@id", "value": item.product_id}]
        products = list(db.products_container.query_items(
            query=query,
            parameters=parameters,
            enable_cross_partition_query=True
        ))
        if not products:
            raise HTTPException(status_code=404, detail="Product not found")

        product = products[0]
        cart_item = {
            "id": str(uuid.uuid4()),
            "user_id": DEMO_USER,
            "product_id": item.product_id,
            "product_name": product["name"],
            "price": product["price"],
            "quantity": item.quantity,
            "subtotal": round(product["price"] * item.quantity, 2)
        }
        db.cart_container.create_item(body=cart_item)
        return {"message": "Item added to cart", "item": cart_item}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/v1/cart/items/{item_id}")
async def remove_from_cart(item_id: str):
    try:
        db.cart_container.delete_item(item=item_id, partition_key=DEMO_USER)
        return {"message": "Item removed from cart"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/orders")
async def create_order():
    try:
        query = "SELECT * FROM c WHERE c.user_id = @user_id"
        parameters = [{"name": "@user_id", "value": DEMO_USER}]
        cart_items = list(db.cart_container.query_items(
            query=query,
            parameters=parameters,
            enable_cross_partition_query=True
        ))

        if not cart_items:
            raise HTTPException(status_code=400, detail="Cart is empty")

        total = 0
        order_items = []
        for item in cart_items:
            order_items.append({
                "product_id": item["product_id"],
                "product_name": item["product_name"],
                "price": item["price"],
                "quantity": item["quantity"],
                "subtotal": item["subtotal"]
            })
            total += item["subtotal"]

        order = {
            "id": str(uuid.uuid4()),
            "user_id": DEMO_USER,
            "items": order_items,
            "total": round(total, 2),
            "status": "confirmed",
            "created_at": datetime.now(timezone.utc).isoformat()
        }

        db.orders_container.create_item(body=order)

        for item in cart_items:
            db.cart_container.delete_item(item=item["id"], partition_key=DEMO_USER)

        return {"message": "Order placed successfully", "order": order}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/orders")
async def list_orders():
    try:
        query = "SELECT * FROM c WHERE c.user_id = @user_id"
        parameters = [{"name": "@user_id", "value": DEMO_USER}]
        items = list(db.orders_container.query_items(
            query=query,
            parameters=parameters,
            enable_cross_partition_query=True
        ))
        return [{k: v for k, v in item.items() if not k.startswith("_")} for item in items]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
