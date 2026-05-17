from pydantic import BaseModel
from typing import Optional


class UserSignup(BaseModel):
    username: str
    email: str
    password: str
    full_name: Optional[str] = None


class UserLogin(BaseModel):
    username: str
    password: str


class PreferenceInput(BaseModel):
    budget_min: float = 0
    budget_max: float = 100000
    purpose: str = "rent"
    property_type: str = "flat"
    locality_type: str = "metropolitan"
    family_status: str = "single"
    cost_sensitivity: float = 5
    safety_priority: float = 5
    internet_need: float = 5
    climate_preference: float = 5
    nightlife_desire: float = 5
    culture_preference: float = 5
    job_market_need: float = 5
    healthcare_need: float = 5


class LocalityPreferenceInput(BaseModel):
    city_id: str
    budget_max: float = 100000
    property_type: str = "flat"
    locality_type: str = "metropolitan"
    cost_sensitivity: float = 5
    safety_priority: float = 5
    internet_need: float = 5
    nightlife_desire: float = 5
    culture_preference: float = 5


class SaveProfile(BaseModel):
    username: str
    profile_name: Optional[str] = None
    budget_min: float = 0
    budget_max: float = 100000
    purpose: str = "rent"
    property_type: str = "flat"
    locality_type: str = "metropolitan"
    family_status: str = "single"
    cost_sensitivity: float = 5
    safety_priority: float = 5
    internet_need: float = 5
    climate_preference: float = 5
    nightlife_desire: float = 5
    culture_preference: float = 5
    job_market_need: float = 5
    healthcare_need: float = 5
    recommended_city: Optional[str] = None
