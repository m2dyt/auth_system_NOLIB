from sqlalchemy import Column, Integer, Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from app.core.database import Base

class AccessRule(Base):
    __tablename__ = "access_rules"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Внешние ключи
    role_id = Column(Integer, ForeignKey("roles.id", ondelete="CASCADE"))
    element_id = Column(Integer, ForeignKey("business_elements.id", ondelete="CASCADE"))
    
    # Права на чтение
    read_permission = Column(Boolean, default=False)
    read_all_permission = Column(Boolean, default=False)
    
    # Права на создание
    create_permission = Column(Boolean, default=False)
    
    # Права на обновление
    update_permission = Column(Boolean, default=False)
    update_all_permission = Column(Boolean, default=False)
    
    # Права на удаление
    delete_permission = Column(Boolean, default=False)
    delete_all_permission = Column(Boolean, default=False)
    
    # Связи
    role = relationship("Role", back_populates="rules")
    element = relationship("BusinessElement", back_populates="rules")
    
    # роль, элемент
    __table_args__ = (
        UniqueConstraint("role_id", "element_id", name="unique_role_element"),
    )
    
    def __repr__(self):
        return f"<AccessRule role={self.role_id} element={self.element_id}>"