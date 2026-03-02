from sqlalchemy import Column, Integer, String

from .model_base import BareBaseModel

class Document(BareBaseModel):
    file_path: str = Column(String)
    hash: str = Column(String)