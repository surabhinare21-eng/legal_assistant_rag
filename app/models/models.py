from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, BigInteger, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from pgvector.sqlalchemy import Vector

Base = declarative_base()

class Document(Base):
    __tablename__ = 'documents'
    id         = Column(Integer, primary_key=True)
    filename   = Column(String(255), nullable=False)
    file_path  = Column(Text, nullable=False)
    file_size  = Column(BigInteger)
    page_count = Column(Integer)
    case_number= Column(String(100))
    doc_type   = Column(String(50))
    status     = Column(String(20), default='processing')
    created_at = Column(DateTime, default=datetime.utcnow)

class DocumentChunk(Base):
    __tablename__ = 'document_chunks'
    id          = Column(Integer, primary_key=True)
    document_id = Column(Integer, ForeignKey('documents.id'), nullable=False)
    chunk_index = Column(Integer, nullable=False)
    chunk_text  = Column(Text, nullable=False)
    embedding   = Column(Vector(768))
    page_number = Column(Integer)
    created_at  = Column(DateTime, default=datetime.utcnow) 
