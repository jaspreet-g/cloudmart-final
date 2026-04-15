from pydantic import BaseModel, Field
from typing import Optional

class Product(BaseModel):
    id: str
    name: str
    category: str
    price: float
    description: str
    image_url: Optional[str] = ""
    in_stock: bool = True

class CartItemRequest(BaseModel):
    product_id: str
    quantity: int = Field(default=1, ge=1)

class HealthResponse(BaseModel):
    status: str
    database: str
    cosmos_endpoint: str
    timestamp: str
