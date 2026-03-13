from sqlalchemy import Column, Integer, String, Float, DateTime
from datetime import datetime
from database import Base


class Product(Base):
    """A product saved by the user"""
    __tablename__ = "products"

    id         = Column(Integer, primary_key=True)
    name       = Column(String(200))
    price      = Column(Float)
    platform   = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id":       self.id,
            "name":     self.name,
            "price":    self.price,
            "platform": self.platform,
        }


class SearchHistory(Base):
    """Every search the user makes"""
    __tablename__ = "search_history"

    id        = Column(Integer, primary_key=True)
    query     = Column(String(500))
    timestamp = Column(DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id":        self.id,
            "query":     self.query,
            "timestamp": self.timestamp.isoformat(),
        }