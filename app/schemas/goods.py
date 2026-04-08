from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime

class GoodsBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    quantity: int = 0

class GoodsCreate(GoodsBase):
    pass

class GoodsUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    quantity: Optional[int] = None
    
    model_config = ConfigDict(extra='forbid')

class GoodsResponse(GoodsBase):
    id: int
    owner_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)