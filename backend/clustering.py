import json
import os
import numpy as np
from sklearn.cluster import KMeans

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

with open(os.path.join(DATA_DIR, "cities.json"), encoding="utf-8") as f:
    CITIES = json.load(f)

with open(os.path.join(DATA_DIR, "localities.json"), encoding="utf-8") as f:
    LOCALITIES = json.load(f)

CITY_FEATURE_KEYS = [
    "cost_of_living", "safety", "internet",
    "climate", "nightlife", "culture", "job_market", "healthcare"
]

LOCALITY_FEATURE_KEYS = [
    "cost_of_living", "safety", "internet",
    "climate", "nightlife", "culture"
]

# Map: score key → preference key
PREF_MAP = {
    "cost_of_living": "cost_sensitivity",
    "safety":         "safety_priority",
    "internet":       "internet_need",
    "climate":        "climate_preference",
    "nightlife":      "nightlife_desire",
    "culture":        "culture_preference",
    "job_market":     "job_market_need",
    "healthcare":     "healthcare_need",
}

# Build normalised city matrix for K-Means (all scores are 0-100, just /100)
_city_matrix = np.array([
    [c["scores"][k] / 100.0 for k in CITY_FEATURE_KEYS]
    for c in CITIES
], dtype=float)

_city_kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
_city_kmeans.fit(_city_matrix)
_city_clusters = _city_kmeans.labels_


def _weighted_match(scores: dict, prefs: dict, keys: list) -> float:
    """
    Compute a bounded [0, 100] match score.

    For each dimension i:
      contribution = weight_i * score_i
      max_possible = weight_i * 100

    match = sum(contributions) / sum(max_possible) * 100

    This is always in [0, 100] regardless of preference values.
    """
    total_weight = 0.0
    weighted_score = 0.0
    for key in keys:
        pref_key = PREF_MAP.get(key)
        weight = prefs.get(pref_key, 5) if pref_key else 5
        score = scores.get(key, 0)
        weighted_score += weight * score
        total_weight += weight * 100.0
    if total_weight == 0:
        return 50.0
    return (weighted_score / total_weight) * 100.0


def _user_norm_vector(prefs: dict, keys: list) -> np.ndarray:
    """Convert user preferences to the same 0-1 scale used in K-Means."""
    vec = []
    for key in keys:
        pref_key = PREF_MAP.get(key)
        val = prefs.get(pref_key, 5) if pref_key else 5
        vec.append(val / 10.0)
    return np.array(vec, dtype=float)


def recommend_cities(prefs: dict, n: int = 5) -> list:
    """
    K-Means + weighted match pipeline:
    1. Cluster 20 cities into 4 clusters (fit once at startup).
    2. Map user preferences to same 0-1 feature space.
    3. Find nearest cluster centroid to user vector.
    4. Score every city by weighted match; apply cluster bonus.
    5. Return top-n sorted by score.
    """
    user_vec = _user_norm_vector(prefs, CITY_FEATURE_KEYS)

    # Find cluster order by centroid distance
    centre_dists = np.linalg.norm(_city_kmeans.cluster_centers_ - user_vec, axis=1)
    cluster_order = np.argsort(centre_dists)

    scored = []
    for i, city in enumerate(CITIES):
        base = _weighted_match(city["scores"], prefs, CITY_FEATURE_KEYS)

        # Cluster proximity bonus (+8 best, +4 second-best)
        if _city_clusters[i] == cluster_order[0]:
            base = min(base + 8, 100)
        elif _city_clusters[i] == cluster_order[1]:
            base = min(base + 4, 100)

        # Soft locality-type penalty
        if city["type"] != prefs.get("locality_type", "metropolitan"):
            base *= 0.88

        # Budget penalty: avg 1BHK rent vs user max budget
        rent_1bhk = city["avg_rent"].get("1bhk", 0)
        budget_max = prefs.get("budget_max", 100000)
        if budget_max > 0 and rent_1bhk > budget_max * 1.5:
            base *= 0.80

        scored.append((i, round(base, 1)))

    scored.sort(key=lambda x: x[1], reverse=True)

    results = []
    for idx, match in scored[:n]:
        city = CITIES[idx]
        scores = city["scores"]

        user_weights = {k: prefs.get(PREF_MAP[k], 5) for k in CITY_FEATURE_KEYS if k in PREF_MAP}
        top_matches = sorted(user_weights, key=lambda k: user_weights[k] * scores.get(k, 0), reverse=True)[:3]

        results.append({
            "id":                 city["id"],
            "name":               city["name"],
            "state":              city["state"],
            "type":               city["type"],
            "match_score":        match,
            "scores":             scores,
            "avg_rent":           city["avg_rent"],
            "avg_buy_price_sqft": city["avg_buy_price_sqft"],
            "description":        city["description"],
            "vibe":               city["vibe"],
            "top_industries":     city["top_industries"],
            "famous_for":         city["famous_for"],
            "image_emoji":        city["image_emoji"],
            "top_matches":        top_matches,
        })

    return results


def recommend_localities(city_id: str, prefs: dict, n: int = 6) -> list:
    """K-Means + weighted match for localities within a city."""
    city_localities = LOCALITIES.get(city_id, [])
    if not city_localities:
        return []

    keys = LOCALITY_FEATURE_KEYS

    loc_matrix = np.array([
        [loc["scores"].get(k, 0) / 100.0 for k in keys]
        for loc in city_localities
    ], dtype=float)

    k = min(3, len(city_localities))
    kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
    kmeans.fit(loc_matrix)

    user_vec = _user_norm_vector(prefs, keys)
    centre_dists = np.linalg.norm(kmeans.cluster_centers_ - user_vec, axis=1)
    cluster_order = np.argsort(centre_dists)

    scored = []
    for i, loc in enumerate(city_localities):
        base = _weighted_match(loc["scores"], prefs, keys)

        if kmeans.labels_[i] == cluster_order[0]:
            base = min(base + 8, 100)

        preferred_prop = prefs.get("property_type", "flat")
        if preferred_prop not in loc.get("property_types", []):
            base *= 0.88

        rent_1bhk = loc["avg_rent"].get("1bhk", 0)
        budget_max = prefs.get("budget_max", 100000)
        if budget_max > 0 and rent_1bhk > budget_max:
            base *= 0.82

        scored.append((i, round(base, 1)))

    scored.sort(key=lambda x: x[1], reverse=True)

    results = []
    for idx, match in scored[:n]:
        loc = city_localities[idx]
        results.append({
            "id":               loc["id"],
            "city_id":          loc["city_id"],
            "name":             loc["name"],
            "locality_type":    loc["locality_type"],
            "match_score":      match,
            "scores":           loc["scores"],
            "property_types":   loc["property_types"],
            "avg_rent":         loc["avg_rent"],
            "avg_buy_price_sqft": loc["avg_buy_price_sqft"],
            "highlights":       loc["highlights"],
            "vibe":             loc["vibe"],
            "population_density": loc["population_density"],
            "contacts":         loc["contacts"],
        })

    return results


def get_all_cities() -> list:
    return CITIES

def get_city(city_id: str):
    return next((c for c in CITIES if c["id"] == city_id), None)

def get_localities(city_id: str) -> list:
    return LOCALITIES.get(city_id, [])
