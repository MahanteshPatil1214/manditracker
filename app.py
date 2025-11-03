import json
from flask import Flask, render_template, request, jsonify
import requests

app = Flask(__name__)

# ==============================================================================
# ✅ API KEY INSERTED
# ==============================================================================

# Your actual Government API Key is now set.
API_KEY = "579b464db66ec23bdd0000013ca15fe853e6402a7fb20f661e2eedb2"

# The official data.gov.in resource path you provided
BASE_API_URL = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070" 

# ==============================================================================
# MOCK DATA (Updated with ALL unique records from the provided CSV)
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

def fetch_mandi_data(state, district, commodity):
    """
    Function to fetch data from the Government API.
    """
    
    # 🎯 FINAL CASED STRATEGY: Use Title Case for ALL filtering values
    state_api_value = state.title() 
    district_api_value = district.title() 
    commodity_api_value = commodity.title() 

    # --- API CALL MODIFIED: Increased limit to 10 to find previous day's data ---
    api_params = {
        "api-key": API_KEY,
        "format": "json",
        "filters[state.keyword]": state_api_value,   
        "filters[district]": district_api_value,     
        "filters[commodity]": commodity_api_value,  
        "sort": "arrival_date", 
        "limit": 10  # Increased limit to search for previous date
    }
    
    try:
        response = requests.get(BASE_API_URL, params=api_params, timeout=10)
        response.raise_for_status() 
        
        raw_data = response.json()
        
        print("\n==============================================")
        print("API Call Params:", api_params)
        print(f"RAW API RESPONSE TOTAL RECORDS: {raw_data.get('total', 0)}")
        print("==============================================\n")
        
        data_records = raw_data.get('records', [])

        if not data_records:
            return {"error": f"No recent records found for '{commodity}' in '{district}' of '{state}'. The market may not have reported data recently, or the name is slightly different in the API's database."}
        
        current_price_record = data_records[0]
        current_date = current_price_record.get("arrival_date")
        
        previous_price_record = None
        
        # Look for the first record that has a different date than the current record
        for record in data_records[1:]:
            if record.get("arrival_date") != current_date:
                previous_price_record = record
                break

        # Confirmed Price/Date field names from debug output
        def normalize_record(record):
             return {
                 "date": record.get("arrival_date", "N/A"), 
                 "min": int(float(record.get("min_price", 0))) if record.get("min_price") else 0,
                 "max": int(float(record.get("max_price", 0))) if record.get("max_price") else 0,
                 "modal": int(float(record.get("modal_price", 0))) if record.get("modal_price") else 0,
                 "unit": record.get("unit", "Quintal"),
                 "commodity_found": record.get("commodity", commodity), 
             }

        normalized_current = normalize_record(current_price_record) if current_price_record else None
        # Previous price will now be None if no record with a different date was found
        normalized_previous = normalize_record(previous_price_record) if previous_price_record else None
        
        final_commodity = normalized_current.get('commodity_found', commodity)
        
        return {
            "commodity": final_commodity.title(), 
            "state": state,
            "district": district,
            "current": normalized_current,
            "previous": normalized_previous
        }

    except requests.exceptions.RequestException as e:
        print(f"API Request failed: {e}")
        return {"error": f"Failed to connect to Mandi API: {e}. Check API key or network."}


# ==============================================================================
# FLASK ROUTES (No change needed here)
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
    """Fetches real-time and previous day prices."""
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
