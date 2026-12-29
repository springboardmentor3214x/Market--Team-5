# from sqlalchemy import Column, Integer, String
# from database import Base


# class User(Base):
#     __tablename__ = "users"

#     id = Column(Integer, primary_key=True, index=True)
#     username = Column(String(50), nullable=False)
#     email = Column(String(255), unique=True, nullable=False)
#     hashed_password = Column(String(255), nullable=False)
from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    DateTime,
    Text,
    JSON,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from database import Base


# 1. Users Table
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)

    research_tasks = relationship("ResearchTask", back_populates="user")
    saved_stocks = relationship("SavedStock", back_populates="user")


# 2. Research Tasks Table
class ResearchTask(Base):
    __tablename__ = "research_tasks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    company_name = Column(String(255), nullable=False)
    symbol = Column(String(50), nullable=False)
    market = Column(String(20), nullable=False)
    period = Column(String(20), default="1y")

    status = Column(String(30), default="pending")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)

    user = relationship("User", back_populates="research_tasks")

    agent_results = relationship("AgentResult", back_populates="research_task")

    source_documents = relationship("SourceDocument", back_populates="research_task")

    research_report = relationship(
        "ResearchReport", back_populates="research_task", uselist=False
    )


# 3. Agent Results Table
class AgentResult(Base):
    __tablename__ = "agent_results"

    id = Column(Integer, primary_key=True, index=True)

    research_task_id = Column(Integer, ForeignKey("research_tasks.id"), nullable=False)

    agent_name = Column(String(50), nullable=False)
    status = Column(String(30), nullable=False)
    result_json = Column(JSON, nullable=True)

    research_task = relationship("ResearchTask", back_populates="agent_results")


# 4. Source Documents Table
class SourceDocument(Base):
    __tablename__ = "source_documents"

    id = Column(Integer, primary_key=True, index=True)

    research_task_id = Column(Integer, ForeignKey("research_tasks.id"), nullable=False)

    agent_name = Column(String(50), nullable=True)
    title = Column(String(500), nullable=True)
    url = Column(Text, nullable=True)
    published_at = Column(DateTime(timezone=True), nullable=True)

    research_task = relationship("ResearchTask", back_populates="source_documents")


# 5. Research Reports Table
class ResearchReport(Base):
    __tablename__ = "research_reports"

    id = Column(Integer, primary_key=True, index=True)

    research_task_id = Column(
        Integer, ForeignKey("research_tasks.id"), nullable=False, unique=True
    )

    report_json = Column(JSON, nullable=False)
    markdown_content = Column(Text, nullable=True)
    pdf_file_path = Column(Text, nullable=True)

    generated_at = Column(DateTime(timezone=True), server_default=func.now())

    research_task = relationship("ResearchTask", back_populates="research_report")


# 6. Saved Stocks Table
class SavedStock(Base):
    __tablename__ = "saved_stocks"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    company_name = Column(String(255), nullable=False)
    symbol = Column(String(50), nullable=False)
    market = Column(String(20), nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="saved_stocks")

    __table_args__ = (
        UniqueConstraint("user_id", "symbol", "market", name="unique_user_saved_stock"),
    )
