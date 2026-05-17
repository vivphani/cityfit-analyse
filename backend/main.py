import re
import io
import base64
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from database import SessionLocal, engine
from models import Base, User, SavedProfile
from schemas import (
    UserSignup, UserLogin, PreferenceInput,
    LocalityPreferenceInput, SaveProfile
)
from clustering import (
    recommend_cities, recommend_localities,
    get_all_cities, get_city, get_localities
)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="CityFit Analyse API", version="2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _simple_hash(password: str) -> str:
    return base64.b64encode(password.encode()).decode()


def _verify_hash(password: str, hashed: str) -> bool:
    return _simple_hash(password) == hashed


# ── Auth ──────────────────────────────────────────────────────────────────────

@app.post("/auth/signup")
def signup(data: UserSignup, db: Session = Depends(get_db)):
    if db.query(User).filter(User.username == data.username).first():
        raise HTTPException(status_code=400, detail="Username already exists")
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    user = User(
        username=data.username,
        email=data.email,
        password_hash=_simple_hash(data.password),
        full_name=data.full_name,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"message": "Account created successfully", "username": user.username}


@app.post("/auth/login")
def login(data: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == data.username).first()
    if not user or not _verify_hash(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid username or password")
    return {
        "message": "Login successful",
        "username": user.username,
        "full_name": user.full_name,
        "email": user.email,
    }


# ── City & Locality Data ──────────────────────────────────────────────────────

@app.get("/cities")
def list_cities():
    return get_all_cities()


@app.get("/cities/{city_id}")
def city_detail(city_id: str):
    city = get_city(city_id)
    if not city:
        raise HTTPException(status_code=404, detail="City not found")
    return city


@app.get("/localities/{city_id}")
def list_localities(city_id: str):
    locs = get_localities(city_id)
    if not locs:
        raise HTTPException(status_code=404, detail="No localities found for this city")
    return locs


# ── Recommendations ───────────────────────────────────────────────────────────

@app.post("/recommend/cities")
def recommend_cities_endpoint(prefs: PreferenceInput):
    results = recommend_cities(prefs.model_dump(), n=5)
    return {"recommended_cities": results, "total": len(results)}


@app.post("/recommend/localities")
def recommend_localities_endpoint(prefs: LocalityPreferenceInput):
    results = recommend_localities(prefs.city_id, prefs.model_dump(), n=6)
    if not results:
        raise HTTPException(status_code=404, detail="No localities found for this city")
    return {"recommended_localities": results, "city_id": prefs.city_id, "total": len(results)}


# ── Document Upload ───────────────────────────────────────────────────────────

@app.post("/upload-doc")
async def upload_document(file: UploadFile = File(...)):
    """Parse uploaded PDF/text and extract preference signals."""
    content = await file.read()
    text = ""

    if file.filename and file.filename.lower().endswith(".pdf"):
        try:
            import pdfplumber
            with pdfplumber.open(io.BytesIO(content)) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Could not parse PDF: {e}")
    else:
        try:
            text = content.decode("utf-8", errors="ignore")
        except Exception:
            raise HTTPException(status_code=400, detail="Could not decode file")

    extracted = _extract_preferences(text)
    return {"extracted_preferences": extracted, "raw_text_preview": text[:500]}


def _extract_preferences(text: str) -> dict:
    text_lower = text.lower()
    prefs = {}

    # Budget extraction
    budget_patterns = [
        r'budget[:\s]+(?:rs\.?\s*|₹\s*)?(\d[\d,]+)',
        r'rent[:\s]+(?:rs\.?\s*|₹\s*)?(\d[\d,]+)',
        r'(?:rs\.?\s*|₹\s*)(\d[\d,]+)\s*(?:per month|pm|monthly)',
        r'(\d+)\s*(?:lakh|lakhs)',
    ]
    for pat in budget_patterns:
        m = re.search(pat, text_lower)
        if m:
            val_str = m.group(1).replace(",", "")
            val = float(val_str)
            if "lakh" in pat:
                val *= 100000
            prefs["budget_max"] = val
            break

    # Property type
    if any(w in text_lower for w in ["villa", "independent house", "bungalow"]):
        prefs["property_type"] = "villa"
    elif any(w in text_lower for w in ["studio", "bachelor"]):
        prefs["property_type"] = "studio"
    elif any(w in text_lower for w in ["flat", "apartment", "bhk"]):
        prefs["property_type"] = "flat"

    # Locality type
    if any(w in text_lower for w in ["metro", "city centre", "city center", "urban", "central"]):
        prefs["locality_type"] = "metropolitan"
    elif any(w in text_lower for w in ["suburb", "quiet", "residential", "peaceful"]):
        prefs["locality_type"] = "suburban"
    elif any(w in text_lower for w in ["rural", "semi-urban", "outskirts", "village"]):
        prefs["locality_type"] = "semi-urban"

    # Purpose
    if any(w in text_lower for w in ["buy", "purchase", "own", "investment"]):
        prefs["purpose"] = "buy"
    elif any(w in text_lower for w in ["rent", "lease", "tenant"]):
        prefs["purpose"] = "rent"

    # Safety
    if any(w in text_lower for w in ["safe", "security", "gated", "protected", "secure"]):
        prefs["safety_priority"] = 8
    elif any(w in text_lower for w in ["unsafe", "crime"]):
        prefs["safety_priority"] = 3

    # Internet
    if any(w in text_lower for w in ["work from home", "wfh", "remote work", "internet", "broadband", "fibre"]):
        prefs["internet_need"] = 9

    # Climate
    if any(w in text_lower for w in ["cool", "cold", "pleasant", "moderate climate"]):
        prefs["climate_preference"] = 8
    elif any(w in text_lower for w in ["hot", "humid", "tropical", "warm climate"]):
        prefs["climate_preference"] = 4

    # Nightlife
    if any(w in text_lower for w in ["nightlife", "entertainment", "pub", "bar", "social life", "party"]):
        prefs["nightlife_desire"] = 8
    elif any(w in text_lower for w in ["quiet life", "peaceful", "no nightlife", "serene"]):
        prefs["nightlife_desire"] = 2

    # Cost sensitivity
    if any(w in text_lower for w in ["affordable", "budget", "low cost", "economical", "cheap"]):
        prefs["cost_sensitivity"] = 8
    elif any(w in text_lower for w in ["luxury", "premium", "high end", "upscale"]):
        prefs["cost_sensitivity"] = 3

    # Family
    if any(w in text_lower for w in ["family", "children", "school", "kids"]):
        prefs["family_status"] = "family"
        prefs["safety_priority"] = prefs.get("safety_priority", 7)
        prefs["healthcare_need"] = 7
    elif any(w in text_lower for w in ["couple", "married", "spouse"]):
        prefs["family_status"] = "couple"

    return prefs


# ── Profiles ──────────────────────────────────────────────────────────────────

@app.post("/save-profile")
def save_profile(profile: SaveProfile, db: Session = Depends(get_db)):
    new_profile = SavedProfile(**profile.model_dump())
    db.add(new_profile)
    db.commit()
    db.refresh(new_profile)
    return {"message": "Profile saved", "id": new_profile.id}


@app.get("/profiles/{username}")
def get_profiles(username: str, db: Session = Depends(get_db)):
    profiles = db.query(SavedProfile).filter(SavedProfile.username == username).all()
    return profiles


@app.get("/")
def home():
    return {"message": "CityFit Analyse API v2.0 — Running", "docs": "/docs"}
