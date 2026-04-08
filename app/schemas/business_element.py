from pydantic import BaseModel, ConfigDict

class BusinessElementBase(BaseModel):
    name: str

class BusinessElementCreate(BusinessElementBase):
    pass

class BusinessElementResponse(BusinessElementBase):
    id: int
    
    model_config = ConfigDict(from_attributes=True)