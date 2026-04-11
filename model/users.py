from sqlalchemy import Column, Integer, String
from model.baseSqlModel import BaseModel


class User(BaseModel):
    __tablename__ = "user"
    id = Column(Integer, primary_key=True)
    name = Column(String(50))
    password = Column(String(50))
    email = Column(String(100))