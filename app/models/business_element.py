from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.core.database import Base

class BusinessElement(Base):
    __tablename__ = "business_elements"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)  # users, goods, shops, orders, access_rules
    
    # Связь с правилами доступа
    rules = relationship("AccessRule", back_populates="element", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<BusinessElement {self.name}>"
    