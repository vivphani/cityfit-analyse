# 🏙️ CityFit Analyse

> **ML & Web Technology Project** — Find your perfect Indian city and neighbourhood using K-Means clustering and lifestyle preference matching.

---

## 📌 Overview

CityFit Analyse is a full-stack web application that helps users discover the best Indian city and locality to live in, based on their lifestyle preferences. Users set priorities across cost, safety, internet speed, climate, nightlife, culture, job market, and healthcare — and the system uses **K-Means clustering** to match them with the most compatible cities and neighbourhoods.

---

## ✨ Features

- 🤖 **K-Means Clustering (k=4)** — Cities are grouped into lifestyle clusters; user preference vectors are matched to the nearest centroid then ranked by weighted similarity
- 📊 **Radar Charts** — Interactive Chart.js radar charts for each city and locality
- 🏘️ **Two-level Recommendation** — First shortlist cities, then drill into specific localities
- 📄 **Document Upload** — Upload a PDF or text doc; backend extracts budget and lifestyle signals using `pdfplumber` and keyword matching
- 🔐 **User Auth** — Signup / login with saved search profiles
- 📞 **Property Contacts** — Fabricated but realistic property manager contacts for each locality
- 🎨 **India-inspired UI** — Earthy saffron, green and ivory theme across 7 web pages

---

## 🗺️ City Coverage

| Category | Cities |
|---|---|
| Major Metros | Mumbai, Delhi, Bangalore, Hyderabad, Chennai, Pune, Kolkata, Ahmedabad |
| Tier-2 Cities | Jaipur, Surat, Lucknow, Kochi, Chandigarh, Indore, Goa |
| Karnataka Cities | Mysore, Mandya, Tumkur, Hubli-Dharwad, Davangere |

**110+ localities** across all 20 cities, each with property type, rent data, highlights, and agent contacts.

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3, FastAPI, Uvicorn |
| ML | scikit-learn (K-Means), NumPy, Pandas |
| Database | SQLite via SQLAlchemy |
| PDF Parsing | pdfplumber |
| Frontend | Vanilla HTML5 / CSS3 / JavaScript (ES6+) |
| Charts | Chart.js (CDN) |
| Auth | Mock auth with base64 hashing (demo) |

---

## 📁 Project Structure

```
cityfit-analyse/
├── backend/
│   ├── data/
│   │   ├── cities.json        # 20 cities with lifestyle scores
│   │   └── localities.json    # 110+ localities with contacts
│   ├── main.py                # FastAPI app & endpoints
│   ├── clustering.py          # K-Means + weighted match logic
│   ├── models.py              # SQLAlchemy models (User, SavedProfile)
│   ├── schemas.py             # Pydantic request/response schemas
│   ├── database.py            # DB engine & session
│   └── requirements.txt
└── frontend/
    ├── index.html             # Landing page
    ├── login.html             # Login
    ├── signup.html            # Sign up
    ├── preferences.html       # 4-step preference form
    ├── cities.html            # City results with radar charts
    ├── localities.html        # Locality results with contacts
    ├── profile.html           # Saved profiles
    ├── style.css              # India-inspired theme
    └── nav.js                 # Shared navbar, auth, API utilities
```

---

## ⚙️ Setup & Run

### Prerequisites
- Python 3.8+
- pip

### 1. Clone the repo
```bash
git clone https://github.com/0xNikhilCodes/cityfit-analyse.git
cd cityfit-analyse
```

### 2. Install dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 3. Start the backend
```bash
python -m uvicorn main:app --port 8000
```

You should see:
```
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000
```

### 4. Open the frontend
Open `frontend/index.html` in your browser.

> The frontend talks directly to `http://localhost:8000` — no separate frontend server needed.

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Health check |
| `POST` | `/auth/signup` | Create account |
| `POST` | `/auth/login` | Login |
| `GET` | `/cities` | List all 20 cities |
| `GET` | `/cities/{city_id}` | Single city detail |
| `GET` | `/localities/{city_id}` | All localities for a city |
| `POST` | `/recommend/cities` | K-Means city recommendations |
| `POST` | `/recommend/localities` | K-Means locality recommendations |
| `POST` | `/upload-doc` | Parse PDF and extract preferences |
| `POST` | `/save-profile` | Save a preference profile |
| `GET` | `/profiles/{username}` | Get saved profiles |

Interactive API docs available at **`http://localhost:8000/docs`**

---

## 🤖 ML Approach

```
User Preferences (1–10 sliders)
        │
        ▼
  Normalize to 0–1 feature vector
        │
        ▼
K-Means (k=4) — pre-fit on 20 city score vectors
        │
        ▼
  Find nearest cluster centroid (+8 bonus for best cluster)
        │
        ▼
  Weighted match score = Σ(weight_i × score_i) / Σ(weight_i × 100) × 100
        │
        ▼
  Apply soft penalties (locality type, budget)
        │
        ▼
  Top-5 cities ranked by final score [0–100%]
        │
        ▼
  Repeat K-Means within selected city's localities → Top-6 localities
```

**Scoring dimensions:** Cost of Living, Safety, Internet Speed, Climate, Nightlife, Culture, Job Market, Healthcare

---

## 📄 Document Upload

Upload a PDF, DOC, or TXT file containing any mention of:
- Budget amounts (e.g. "₹25,000 rent budget")
- Property preference (e.g. "looking for a flat")
- Work style (e.g. "work from home")
- Lifestyle keywords (e.g. "safe gated community", "nightlife", "cool climate")

The backend uses `pdfplumber` for PDF text extraction and regex + keyword matching to auto-fill your preference form.

---

## 🗺️ App Pages

| Page | Description |
|---|---|
| `index.html` | Landing page with features and city coverage |
| `login.html` | Login form |
| `signup.html` | Registration form |
| `preferences.html` | 4-step form: Basic Info → Location → Lifestyle Sliders → Doc Upload |
| `cities.html` | Top 5 city recommendations with radar charts and score bars |
| `localities.html` | Top 6 locality cards with mini radar charts and contact modal |
| `profile.html` | Saved searches and last preference summary |

---

## 📸 User Flow

```
Sign Up / Login
      ↓
Set Preferences (4 steps)
   • Budget & purpose
   • Property & locality type
   • Lifestyle sliders (8 factors)
   • Optional PDF upload
      ↓
City Results
   • Radar charts per city
   • Match % (K-Means powered)
   • Score bars for all 8 dimensions
      ↓
Explore Localities
   • Mini radar charts per neighbourhood
   • Property types & rent data
   • Contact property agents
```

---

## 👨‍💻 Author

**Viv Phani** — ML & Web Technology Course Project

---

*Data is curated/enriched for demonstration. Property contacts are fabricated.*
