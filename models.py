from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from database import Base

class Contact(Base):
    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True, index=True)
    phoneNumber = Column(String, index=True, nullable=True)
    email = Column(String, index=True, nullable=True)
    linkedId = Column(Integer, nullable=True)
    linkPrecedence = Column(String, default="primary") # primary or secondary
    createdAt = Column(DateTime(timezone=True), server_default=func.now())
    updatedAt = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())
    deletedAt = Column(DateTime(timezone=True), nullable=True)
