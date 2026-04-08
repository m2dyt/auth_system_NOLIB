from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import datetime
from app.models.orders import OrderStatus

class OrderItemBase(BaseModel):
    goods_id: int
    quantity: int
    price: float

class OrdersBase(BaseModel):
    pass

class OrdersCreate(BaseModel):
    items: List[OrderItemBase]

class OrdersUpdate(BaseModel):
    status: Optional[OrderStatus] = None
    
    model_config = ConfigDict(extra='forbid')

class OrdersResponse(BaseModel):
    id: int
    total_amount: float
    status: OrderStatus
    owner_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)