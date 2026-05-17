from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.sql import func
from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    password_hash = Column(String)
    full_name = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class SavedProfile(Base):
    __tablename__ = "saved_profiles"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, index=True)
    profile_name = Column(String, nullable=True)
    budget_min = Column(Float, default=0)
    budget_max = Column(Float, default=100000)
    purpose = Column(String, default="rent")
    property_type = Column(String, default="flat")
    locality_type = Column(String, default="metropolitan")
    family_status = Column(String, default="single")
    cost_sensitivity = Column(Float, default=5)
    safety_priority = Column(Float, default=5)
    internet_need = Column(Float, default=5)
    climate_preference = Column(Float, default=5)
    nightlife_desire = Column(Float, default=5)
    culture_preference = Column(Float, default=5)
    job_market_need = Column(Float, default=5)
    healthcare_need = Column(Float, default=5)
    recommended_city = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
