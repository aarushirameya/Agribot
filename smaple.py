# agribot.py

import json
import pickle
from flask import Flask, request, jsonify, render_template_string, url_for
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)

# Load ML model and encoders
with open('crop_model.pkl', 'rb') as f:
    model = pickle.load(f)
with open('target_encoder.pkl', 'rb') as f:
    target_le = pickle.load(f)
with open('feature_encoders.pkl', 'rb') as f:
    feature_encoders = pickle.load(f)
with open('crop_info.pkl', 'rb') as f:
    crop_info = pickle.load(f)

# Sample data for dropdowns (simplified for brevity)
crops_data = {
    'Rice': {
        'States': {
            'Punjab': ['Ludhiana', 'Amritsar'],
            'Uttar Pradesh': ['Varanasi', 'Ghaziabad']
        },
        'Season': ['Kharif', 'Rabi']
    },
    'Wheat': {
        'States': {
            'Punjab': ['Ludhiana', 'Amritsar'],
            'Uttar Pradesh': ['Meerut', 'Kanpur']
        },
        'Season': ['Rabi']
    }
}

soil_types = ['Clay', 'Sandy', 'Loam', 'Black Cotton', 'Red', 'Alluvial']

# Localization dictionaries
state_name_hi = {'Punjab': 'पंजाब', 'Uttar Pradesh': 'उत्तर प्रदेश'}
district_name_hi = {'Ludhiana': 'लुधियाना', 'Amritsar': 'अमृतसर', 'Varanasi': 'वाराणसी', 'Ghaziabad': 'गाज़ियाबाद'}
soil_type_hi = {'Clay': 'मिट्टी', 'Sandy': 'रेतीली', 'Loam': 'दोमट', 'Black Cotton': 'काली मिट्टी', 'Red': 'लाल मिट्टी', 'Alluvial': 'मैल'}
season_name_hi = {'Kharif': 'खरीफ', 'Rabi': 'रबी'}

crop_name_hi = {'Rice': 'चावल', 'Wheat': 'गेहूं'}

LANGS = {
    'english': {...},  # Your existing English labels as dict
    'hindi': {...}    # Your existing Hindi labels as dict
}

# Pull list of states
def get_states():
    states = set()
    for crop in crops_data.values():
        states.update(crop['States'].keys())
    return sorted(states)

# Create mapping state to districts
def get_state_district_map():
    mapping = {}
    for crop in crops_data.values():
        for state, districts in crop['States'].items():
            mapping.setdefault(state, set()).update(districts)
    return {k: sorted(v) for k, v in mapping.items()}

all_states = get_states()
state_district_map = get_state_district_map()

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="{{ lang }}">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{{ strings.title }}</title>
<style>
/* CSS styles here (as per previous examples or your existing styles) */
</style>
</head>
<body>
<div class="container">
<header>
    <img src="{{ url_for('static', filename='logo.png') }}" alt="Logo" style="height:75px; float:left">
    <div style="float:right; font-size:2rem; font-weight:bold;">{{ strings.app_name }}</div>
    <div style="clear:both;"></div>
</header>
<h1 style="text-align:center;">{{ strings.title }}</h1>

<div>
    <label>{{ strings.language }}</label>
    <select id="language" onchange="changeLang()">
        <option value="english" {% if lang=='english' %}selected{% endif %}>English</option>
        <option value="hindi" {% if lang=='hindi' %}selected{% endif %}>हिन्दी</option>
    </select>
</div>

<div>
    <label>{{ strings.state }}</label>
    <select id="state" onchange="populateDistricts()"></select>
</div>

<div>
    <label>{{ strings.district }}</label>
    <select id="district"></select>
</div>

<div>
    <label>{{ strings.soil }}</label>
    <select id="soil"></select>
</div>

<div>
    <label>{{ strings.season }}</label>
    <select id="season"></select>
</div>

<button onclick="getRecommendation()">{{ strings.submit }}</button>

<div id="results"></div>

<footer>
<h3>{{ strings.soil_health_resources }}</h3>
<ul>
{% for text, url in strings.soil_links %}
  <li><a href="{{ url }}" target="_blank">{{ text }}</a></li>
{% endfor %}
</ul>
<h3>{{ strings.market_resources }}</h3>
<ul>
{% for text, url in strings.market_links %}
  <li><a href="{{ url }}" target="_blank">{{ text }}</a></li>
{% endfor %}
</ul>
</footer>

<script>
const lang = "{{ lang }}";
const stateDistrictMap = {{ state_district_map_json | safe }};
const states = {{ states_json | safe }};
const soilTypes = {{ soil_types_json | safe }};
const stateNameHi = {{ state_name_hi_json | safe }};
const districtNameHi = {{ district_name_hi_json | safe }};
const soilTypeHi = {{ soil_type_hi_json | safe }};
const seasonNameHi = {{ season_name_hi_json | safe }};
const cropNameHi = {{ crop_name_hi_json | safe }};
const strings = {{ strings_json | safe }};
const cropInfo = {{ crop_info_json | safe }};

function changeLang() {
    window.location.href = '/?lang=' + document.getElementById('language').value;
}

function populateStates() {
    const sel = document.getElementById('state');
    sel.innerHTML = '<option value="">' + strings.select_state + '</option>';
    states.forEach(s => {
        let name = lang === 'hindi' ? (stateNameHi[s] || s) : s;
        sel.add(new Option(name, s));
    });
}

function populateDistricts() {
    const state = document.getElementById('state').value;
    const sel = document.getElementById('district');
    sel.innerHTML = '<option value="">' + strings.select_district + '</option>';
    if (stateDistrictMap[state]) {
        stateDistrictMap[state].forEach(d => {
            let name = lang === 'hindi' ? (districtNameHi[d] || d) : d;
            sel.add(new Option(name, d));
        });
    }
}

function populateSoil() {
    const sel = document.getElementById('soil');
    sel.innerHTML = '<option value="">' + strings.select_soil + '</option>';
    soilTypes.forEach(s => {
        let name = lang === 'hindi' ? (soilTypeHi[s] || s) : s;
        sel.add(new Option(name, s));
    });
}

function populateSeason() {
    const sel = document.getElementById('season');
    sel.innerHTML = '<option value="">' + strings.select_season + '</option>';
    Object.keys(seasonNameHi).forEach(s => {
        let name = lang === 'hindi' ? (seasonNameHi[s] || s) : s;
        sel.add(new Option(name, s));
    });
}

async function getRecommendation() {
    const state = document.getElementById('state').value;
    const district = document.getElementById('district').value;
    const soil = document.getElementById('soil').value;
    const season = document.getElementById('season').value;

    if (!state || !district || !soil || !season) {
        alert(strings.fill_all);
        return;
    }

    const resDiv = document.getElementById('results');
    resDiv.innerHTML = '<p>' + strings.processing + '</p>';

    try {
        const response = await fetch('/api/recommend', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ state, district, soil, season, lang })
        });

        const data = await response.json();

        if (data.error) {
            resDiv.innerHTML = '<p>' + data.error + '</p>';
            return;
        }

        if (data.length === 0) {
            resDiv.innerHTML = '<p>' + strings.no_recommendation + '</p>';
            return;
        }

        let html = '';
        data.forEach(item => {
            let crop = lang === 'hindi' ? (cropNameHi[item.crop] || item.crop) : item.crop;
            let seasonName = lang === 'hindi' ? (seasonNameHi[item.info.Season] || item.info.Season) : item.info.Season;
            html += `<div class="card">
            <b>${crop} (${item.confidence}%)</b>
            <p>${lang === 'hindi' ? 'मौसम' : 'Season'}: ${seasonName}</p>
            <p>${lang === 'hindi' ? 'कटाई का समय' : 'Harvest'}: ${item.info.harvesting_period || 'N/A'}</p>
            <p>${lang === 'hindi' ? 'सिंचाई' : 'Irrigation'}: ${item.info.irrigation || 'N/A'}</p>
            <p>${lang === 'hindi' ? 'उर्वरक' : 'Fertilizers'}: ${item.info.fertilizer || 'N/A'}</p>
            <p>${lang === 'hindi' ? 'बाजार मूल्य' : 'Market Price'}: ${item.market_price || 'N/A'}</p>
            </div>`;
        });

        resDiv.innerHTML = html;

        setTimeout(() => {
            if (confirm(strings.voice_prompt)) {
                let text = data.map(item => {
                    let name = lang === 'hindi' ? (cropNameHi[item.crop] || item.crop) : item.crop;
                    return lang === 'hindi' ? `${name} ${item.confidence} प्रतिशत` : `${name} ${item.confidence} percent`;
                }).join(', ');

                let utterance = new SpeechSynthesisUtterance(text);
                utterance.lang = lang === 'hindi' ? 'hi-IN' : 'en-US';
                speechSynthesis.speak(utterance);
            }
        }, 300);
    } catch (error) {
        resDiv.innerHTML = '<p>' + strings.error_fetching + '</p>';
    }
}

window.onload = function () {
    populateStates();
    populateDistricts();
    populateSoil();
    populateSeason();
};
</script>
</body>
</html>
"""

from flask import request, jsonify, render_template_string

@app.route("/")
def index():
    lang = request.args.get("lang", "english")
    if lang not in ["english", "hindi"]:
        lang = "english"
    strings = LANGS[lang]
    return render_template_string(
        HTML_TEMPLATE,
        lang=lang,
        strings=strings,
        strings_json=json.dumps(strings),
        states_json=json.dumps(all_states),
        state_district_map_json=json.dumps(state_district_map),
        state_name_hi_json=json.dumps(state_name_hi),
        district_name_hi_json=json.dumps(district_name_hi),
        soil_type_hi_json=json.dumps(soil_type_hi),
        season_name_hi_json=json.dumps(season_name_hi),
        crop_name_hi_json=json.dumps(crop_name_hi),
        crop_info_json=json.dumps(crop_info),
        soil_types_json=json.dumps(soil_types),
    )

@app.route("/api/recommend", methods=["POST"])
def recommend():
    data = request.json
    for key in ["state", "district", "soil", "season", "lang"]:
        if key not in data or not data[key]:
            return jsonify({"error": f"Missing field: {key}"}), 400
    try:
        features = [
            feature_encoders[f].transform([data[f]])[0]
            for f in ["state", "district", "season", "soil"]
        ]
        probs = model.predict_proba([features])[0]
        crops = target_le.classes_
        top = sorted(zip(probs, crops), reverse=True)[:3]

        results = [
            {"crop": c, "confidence": int(p * 100), "info": crop_info.get(c, {}), "market_price": "N/A"}
            for p, c in top
        ]
        return jsonify(results)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    # Run the app on all interfaces on port 8000
    app.run(host="0.0.0.0", port=8000, debug=False)
