import json
from flask import Flask, render_template, request, jsonify
import requests
from collections import defaultdict

app = Flask(__name__)

# ==============================================================================
# API KEY & BASE URL
# ==============================================================================

# Your actual Government API Key is now set.
API_KEY = "579b464db66ec23bdd0000013ca15fe853e6402a7fb20f661e2eedb2"

# The official data.gov.in resource path you provided
BASE_API_URL = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070" 

# ==============================================================================
# MOCK DATA 
# ==============================================================================

MOCK_DATA = {
    "Andhra Pradesh": {
        "Chittor": ["Tomato"]
    },
    "Bihar": {
        "Kishanganj": ["Onion", "Potato"]
    },
    "Gujarat": {
        "Amreli": ["Brinjal", "Cabbage", "Cauliflower", "Coriander(Leaves)", "Ginger(Green)", "Green Chilli", "Guar", "Lemon", "Tomato", "Bhindi(Ladies Finger)"],
        "Anand": ["Banana"],
        "Chhota Udaipur": ["Cotton", "Maize"]
    },
    "Haryana": {
        "Bhiwani": ["Apple", "Bottle Gourd", "Cabbage", "Cauliflower", "Guava", "Onion", "Pomegranate", "Potato", "Raddish", "Tomato"],
        "Gurgaon": ["Apple", "Banana", "Bitter Gourd", "Bottle Gourd", "Cabbage", "Carrot", "Cauliflower", "Guava", "Onion", "Pomegranate", "Potato", "Tomato", "Bhindi(Ladies Finger)"],
        "Rewari": ["Banana", "Brinjal", "Cabbage", "Capsicum", "Onion", "Potato", "Raddish"]
    },
    "Himachal Pradesh": {
        "Kangra": ["Apple", "Banana", "Beetroot", "Bitter Gourd", "Bottle Gourd", "Brinjal", "Cabbage", "Capsicum", "Carrot", "Cauliflower", "Colacasia", "Coriander(Leaves)", "Cucumbar(Kheera)", "French Beans (Frasbean)", "Garlic", "Ginger(Green)", "Green Chilli", "Guava", "Indian Colza(Sarson)", "Lemon", "Mashrooms", "Methi(Leaves)", "Mousambi(Sweet Lime)", "Onion", "Orange", "Papaya", "Peas Wet", "Persimon(Japani Fal)", "Pineapple", "Pomegranate", "Potato", "Pumpkin", "Raddish", "Spinach", "Tomato", "Turnip", "Bhindi(Ladies Finger)"]
    },
    "Jammu And Kashmir": {
        "Kathua": ["Apple", "Banana", "Bitter Gourd", "Bottle Gourd", "Brinjal", "Cabbage", "Capsicum", "Carrot", "Cauliflower", "Coriander(Leaves)", "Cucumbar(Kheera)", "Garlic", "Ginger(Green)", "Guava", "Indian Beans (Seam)", "Kinnow", "Knool Khol", "Lemon", "Mashrooms", "Mousambi(Sweet Lime)", "Onion", "Orange", "Papaya", "Peas Wet", "Pineapple", "Pomegranate", "Potato", "Pumpkin", "Raddish", "Round Gourd", "Spinach", "Tomato", "Turnip", "Bhindi(Ladies Finger)"]
    },
    "Karnataka": { # New entry based on request
        "Bangalore": ["Tomato", "Onion", "Potato"],
        "Mysore": ["Rice", "Banana", "Coconut"]
    },
    "Kerala": {
        "Alappuzha": ["Amaranthus", "Amphophalus", "Ashgourd", "Banana", "Banana - Green", "Beetroot", "Bitter Gourd", "Bottle Gourd", "Brinjal", "Cabbage", "Capsicum", "Carrot", "Cauliflower", "Colacasia", "Cowpea(Veg)", "Cucumbar(Kheera)", "Ginger(Green)", "Green Chilli", "Mango", "Onion", "Bhindi(Ladies Finger)"],
        "Ernakulam": ["Amaranthus", "Arecanut(Betelnut/Supari)", "Ashgourd", "Banana", "Banana - Green", "Beetroot", "Bitter Gourd", "Black Pepper", "Bottle Gourd", "Brinjal", "Cabbage", "Carrot", "Cauliflower", "Coconut Seed", "Colacasia", "Cowpea(Veg)", "Cucumbar(Kheera)", "Drumstick", "Elephant Yam (Suran)", "Field Pea", "Ginger(Dry)", "Ginger(Green)", "Green Chilli", "Indian Beans (Seam)", "Lemon", "Little Gourd (Kundru)", "Mango (Raw-Ripe)", "Onion", "Pineapple", "Potato", "Pumpkin", "Snakeguard", "Tapioca", "Tomato", "Bhindi(Ladies Finger)"],
        "Idukki": ["Banana", "Ginger(Green)"],
        "Kottayam": ["Amaranthus", "Amphophalus", "Ashgourd", "Banana", "Banana - Green", "Beetroot", "Bitter Gourd", "Brinjal", "Cabbage", "Cauliflower", "Coconut", "Colacasia", "Cowpea(Veg)", "Cucumbar(Kheera)", "Drumstick", "Elephant Yam (Suran)", "Ginger(Green)", "Green Chilli", "Indian Beans (Seam)", "Lemon", "Little Gourd (Kundru)", "Mango (Raw-Ripe)", "Onion", "Pineapple", "Potato", "Pumpkin", "Snakeguard", "Tapioca", "Tomato", "Bhindi(Ladies Finger)"],
        "Kozhikode(Calicut)": ["Amaranthus", "Amphophalus", "Ashgourd", "Banana - Green", "Beetroot", "Bitter Gourd", "Bottle Gourd", "Brinjal", "Cabbage", "Carrot", "Cauliflower", "Cluster Beans", "Coconut Seed", "Cowpea(Veg)", "Cucumbar(Kheera)", "Drumstick", "French Beans (Frasbean)", "Ginger(Green)", "Green Chilli", "Onion", "Potato", "Pumpkin", "Raddish", "Snakeguard", "Tomato", "Bhindi(Ladies Finger)"],
        "Pathanamthitta": ["Coconut Oil"],
        "Thirssur": ["Cowpea(Veg)", "Cucumbar(Kheera)", "Green Chilli", "Onion", "Potato", "Pumpkin", "Tapioca", "Tomato", "Duster Beans"],
        "Thiruvananthapuram": ["Amaranthus", "Ashgourd", "Banana", "Bitter Gourd", "Brinjal", "Cabbage", "Carrot", "Cauliflower", "Cluster Beans", "Colacasia", "Cowpea(Veg)", "Drumstick", "Elephant Yam (Suran)", "Green Chilli", "Pineapple", "Pumpkin", "Snakeguard"],
        "Wayanad": ["Amaranthus", "Banana", "Bitter Gourd", "Coffee", "Cowpea(Veg)", "Cucumbar(Kheera)", "Ginger(Dry)", "Green Chilli", "Paddy(Dhan)(Common)", "Pepper Ungarbled", "Pumpkin", "Rubber"]
    },
    "Madhya Pradesh": {
        "Dhar": ["Cotton"],
        "Jabalpur": ["Maize"],
        "Jhabua": ["Soyabean"],
        "Panna": ["Wheat"],
        "Raisen": ["Wheat"],
        "Ujjain": ["Onion"],
        "Vidisha": ["Soyabean"]
    },
    "Nagaland": {
        "Kohima": ["Beans", "Cabbage", "Carrot", "Ginger(Green)", "Potato"],
        "Mokokchung": ["Ashgourd", "Banana - Green", "Bitter Gourd", "Cabbage", "Cauliflower", "Chow Chow", "Pumpkin", "Bhindi(Ladies Finger)"],
        "Tsemenyu": ["Banana", "Beans", "Chow Chow", "Leafy Vegetable", "Papaya", "Yam (Ratalu)"]
    },
    "Odisha": {
        "Boudh": ["Banana - Green", "Bhindi(Ladies Finger)", "Bitter Gourd", "Bottle Gourd", "Brinjal", "Cabbage", "Cauliflower", "Cucumbar(Kheera)", "Pointed Gourd (Parval)", "Pumpkin", "Tomato"],
        "Khurda": ["Bitter Gourd", "Brinjal", "Cauliflower", "Fish", "Garlic", "Ginger(Dry)", "Onion", "Pointed Gourd (Parval)", "Potato", "Tomato"]
    },
    "Punjab": {
        "Ludhiana": ["Bottle Gourd", "Onion", "Potato", "Raddish"],
        "Patiala": ["Onion", "Potato", "Tomato"]
    },
    "Rajasthan": {
        "Balotra": ["Green Gram (Moong)(Whole)", "Moath Dal", "Onion", "Potato", "Tomato"],
        "Dungarpur": ["Cabbage"],
        "Hanumangarh": ["Bajra(Pearl Millet/Cumbu)", "Bengal Gram(Gram)(Whole)", "Onion", "Potato", "Tomato"]
    },
    "Telangana": {
        "Adilabad": ["Maize"],
        "Karimnagar": ["Cotton", "Maize"],
        "Khammam": ["Paddy(Dhan)(Common)"],
        "Warangal": ["Beetroot", "Bhindi(Ladies Finger)", "Bitter Gourd", "Brinjal", "Cabbage", "Capsicum", "Carrot", "Cauliflower", "Colacasia", "Cucumbar(Kheera)", "Field Pea", "French Beans (Frasbean)", "Green Chilli", "Potato", "Ridgeguard(Tori)", "Tomato"]
    },
    "Tripura": {
        "Dhalai": ["Ashgourd", "Banana - Green", "Bitter Gourd", "Bottle Gourd", "Brinjal", "Colacasia"]
    },
    "Uttar Pradesh": {
        "Badaun": ["Paddy(Dhan)(Common)", "Potato"],
        "Bulandshahar": ["Bhindi(Ladies Finger)", "Bottle Gourd", "Brinjal", "Cauliflower", "Cucumbar(Kheera)", "Garlic", "Ginger(Green)", "Green Chilli", "Lemon", "Onion", "Potato", "Pumpkin"],
        "Etawah": ["Onion", "Paddy(Dhan)(Basmati)", "Potato", "Tomato"],
        "Ghazipur": ["Green Chilli"],
        "Hathras": ["Onion", "Potato", "Tomato"],
        "Khiri (Lakhimpur)": ["Apple", "Bhindi(Ladies Finger)", "Bottle Gourd", "Brinjal", "Cabbage", "Garlic", "Green Chilli", "Gur(Jaggery)", "Lemon", "Onion", "Pointed Gourd (Parval)", "Potato", "Pumpkin", "Tomato", "Wheat"],
        "Mau(Maunathbhanjan)": ["Apple", "Banana", "Bhindi(Ladies Finger)", "Bitter Gourd", "Bottle Gourd", "Brinjal", "Cauliflower", "Cucumbar(Kheera)", "Green Chilli", "Onion", "Potato", "Tomato"],
        "Prayagraj": ["Onion"],
        "Rampur": ["Paddy(Dhan)(Common)", "Wood"],
        "Sambhal": ["Apple", "Bottle Gourd", "Brinjal", "Cauliflower", "Onion", "Potato", "Tomato"]
    },
    "West Bengal": {
        "Hooghly": ["Bhindi(Ladies Finger)", "Bitter Gourd", "Brinjal", "Cauliflower", "Garlic", "Ginger(Dry)", "Green Chilli", "Onion", "Pointed Gourd (Parval)", "Potato", "Rice", "Ridgeguard(Tori)", "Tomato"],
        "Murshidabad": ["Jute", "Rice"]
    }
}

# Helper to map a user-friendly name (e.g., 'Maharashtra') to its key in MOCK_DATA
ALL_STATES = list(MOCK_DATA.keys())


# ==============================================================================
# Helper functions for API interaction (REAL API LOGIC)
# ==============================================================================

def normalize_record(record, default_commodity):
    """Helper to convert API response fields to consistent types."""
    return {
        "date": record.get("arrival_date", "N/A"), 
        "min": int(float(record.get("min_price", 0))) if record.get("min_price") else 0,
        "max": int(float(record.get("max_price", 0))) if record.get("max_price") else 0,
        "modal": int(float(record.get("modal_price", 0))) if record.get("modal_price") else 0,
        "unit": record.get("unit", "Quintal"),
        "commodity_found": record.get("commodity", default_commodity), 
    }

def fetch_mandi_data(state, district, commodity):
    """
    Function to fetch current price, district-wide price range, AND historical data.
    """
    
    state_api_value = state.title() 
    district_api_value = district.title() 
    commodity_api_value = commodity.title() 

    # --- 1. FIRST API CALL: Fetch Current Price (Exact Match) ---
    current_params = {
        "api-key": API_KEY,
        "format": "json",
        "filters[state.keyword]": state_api_value,    
        "filters[district]": district_api_value,      
        "filters[commodity]": commodity_api_value,   
        "sort": "arrival_date", 
        "limit": 1
    }
    
    current_price_record = None
    # NEW: Variable to explicitly track API errors/timeouts
    current_error = None
    
    try:
        response = requests.get(BASE_API_URL, params=current_params, timeout=10)
        response.raise_for_status() 
        raw_data = response.json()
        data_records = raw_data.get('records', [])

        if data_records:
            current_price_record = data_records[0]
        
    except requests.exceptions.RequestException as e:
        print(f"Current Price API Request failed: {e}")
        # Capture the specific timeout/connection error
        current_error = f"Failed to fetch current price: API connection timed out or failed. Please try again."

    # --- CRITICAL CHECK: Exit immediately if the main price record failed to fetch ---
    if current_error or not current_price_record:
        return {"error": current_error or f"No recent records found for '{commodity}' in '{district}' of '{state}'. Please try a different combination."}


    # --- 2. SECOND API CALL: Fetch Historical/Range Data (Broad District Search) ---
    # This section remains unchanged as it is independent of Call 1's success.
    historical_params = {
        "api-key": API_KEY,
        "format": "json",
        "filters[state.keyword]": state_api_value,    
        "filters[district]": district_api_value,      
        "sort": "arrival_date", 
        "limit": 50 
    }
    
    min_prices = []
    max_prices = []
    
    try:
        response = requests.get(BASE_API_URL, params=historical_params, timeout=10)
        response.raise_for_status() 
        raw_data = response.json()
        data_records = raw_data.get('records', [])

        # Calculate District-Wide Range from all fetched records
        for record in data_records:
            try:
                min_prices.append(int(float(record.get("min_price", 0))))
                max_prices.append(int(float(record.get("max_price", 0))))
            except ValueError:
                continue 

    except requests.exceptions.RequestException as e:
        print(f"Range API Request failed: {e}")

    # --- 3. THIRD API CALL: Fetch 30-Day History for Trend Chart (Specific Commodity) ---
    # This section remains unchanged as it is independent of Call 1's success.
    trend_params = {
        "api-key": API_KEY,
        "format": "json",
        "filters[state.keyword]": state_api_value,
        "filters[district]": district_api_value,
        "filters[commodity]": commodity_api_value,
        "sort": "arrival_date",
        "limit": 30 # Fetch up to 30 days of data
    }

    historical_trend_data = []

    try:
        response = requests.get(BASE_API_URL, params=trend_params, timeout=10)
        response.raise_for_status() 
        raw_data = response.json()
        trend_records = raw_data.get('records', [])
        
        # Normalize and filter out records with zero modal price
        for record in trend_records:
            normalized = normalize_record(record, commodity)
            if normalized['modal'] > 0:
                historical_trend_data.append({
                    "date": normalized['date'],
                    "modal": normalized['modal']
                })

    except requests.exceptions.RequestException as e:
        print(f"Trend API Request failed: {e}")
        # Proceed with empty list if the API call failed

    # --- 4. Final Data Assembly ---
    normalized_current = normalize_record(current_price_record, commodity)
    
    # Calculate the district range or set placeholders
    district_range = {
        "date": normalized_current.get('date'),
        "min_district": min(min_prices) if min_prices else 0,
        "max_district": max(max_prices) if max_prices else 0,
        "unit": "Quintal"
    }

    final_commodity = normalized_current.get('commodity_found', commodity)
    
    return {
        "commodity": final_commodity.title(), 
        "state": state,
        "district": district,
        "current": normalized_current,
        "range": district_range,
        "history": historical_trend_data 
    }


# ==============================================================================
# FLASK ROUTES (Unchanged)
# ==============================================================================

@app.route("/")
def index():
    """Renders the main selection page."""
    return render_template("index.html", states=ALL_STATES)

@app.route("/api/get_districts", methods=["POST"])
def get_districts():
    """Returns districts (markets) for a selected state (using static mock list)."""
    state = request.json.get("state")
    districts = sorted(list(MOCK_DATA.get(state, {}).keys()))
    return jsonify({"districts": districts})

@app.route("/api/get_commodities", methods=["POST"])
def get_commodities():
    """Returns commodities (API-strict names) for a selected district."""
    state = request.json.get("state")
    district = request.json.get("district")
    
    # Returns the API-required Title Case name for the frontend to send back
    commodities_api_names = MOCK_DATA.get(state, {}).get(district, [])
    return jsonify({"commodities": sorted(commodities_api_names)})


@app.route("/api/get_prices", methods=["POST"])
def get_prices():
    """Fetches real-time and previous day prices, and history."""
    data = request.json
    state = data.get("state")
    district = data.get("district")
    commodity = data.get("commodity") 

    if not all([state, district, commodity]):
        return jsonify({"error": "Missing selection parameters."}), 400

    price_data = fetch_mandi_data(state, district, commodity)
    
    return jsonify(price_data)

if __name__ == "__main__":
    app.run(debug=True)