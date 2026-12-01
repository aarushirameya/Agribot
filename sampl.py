# agribot_app.py
import json
import pickle
from flask import Flask, request, jsonify, render_template_string
from dotenv import load_dotenv
load_dotenv()
app = Flask(__name__)
# Load model and encoders
with open('crop_model.pkl', 'rb') as f:
    model = pickle.load(f)
with open('target_label_encoder.pkl', 'rb') as f:
    target_le = pickle.load(f)
with open('feature_label_encoders.pkl', 'rb') as f:
    feature_label_encoders = pickle.load(f)
crops_data = {
    'Rice': {
        'States': {
            'West Bengal': ['Burdwan', 'Murshidabad', 'Hooghly', 'Nadia', 'Cooch Behar', 'Birbhum'],
            'Uttar Pradesh': ['Varanasi', 'Gorakhpur', 'Prayagraj', 'Bareilly', 'Ghaziabad'],
            'Punjab': ['Amritsar', 'Ludhiana', 'Patiala', 'Firozpur', 'Sangrur'],
            # ...
        },
        'Season': ['Kharif', 'Rabi', 'Zaid']
    },
    # Add other crops as needed
}
soil_types = ['Clay', 'Sandy', 'Loam', 'Black Cotton', 'Red', 'Alluvial']
def get_all_states():
    s = set()
    for cinfo in crops_data.values():
        s.update(cinfo['States'].keys())
    return sorted(s)
def generate_state_district_map():
    sd_map = {}
    for cinfo in crops_data.values():
        for state, districts in cinfo['States'].items():
            sd_map.setdefault(state, set()).update(districts)
    return {k: sorted(list(v)) for k, v in sd_map.items()}
all_states = get_all_states()
state_district_map = generate_state_district_map()
crop_name_hindi = {
    "Rice": "चावल",
    "Wheat": "गेहूं",
    "Maize": "मक्का",
    "Cotton": "कपास",
    "Sugarcane": "गन्ना",
    "Soybean": "सोयाबीन",
    "Tea": "चाय"
}
LANG_STRINGS = {
    'english': {
        'title': 'Smart Krishi Portal',
        'labels': {
            'language': 'Language',
            'state': 'State',
            'district': 'District',
            'soil': 'Soil Type',
            'season': 'Season',
            'submit': 'Get Recommendation',
            'select_state': 'Select State',
            'select_district': 'Select District',
            'select_soil': 'Select Soil Type',
            'select_season': 'Select Season',
            'fill_all': 'Please fill all fields.',
            'processing': 'Processing...',
            'no_recommendation': 'No recommendations found.',
            'error_fetching': 'Error fetching recommendations.',
            'voice_prompt': 'Would you like to hear the recommendations?',
            'soil_health_resources': 'Soil Health Resources',
            'market_price_resources': 'Market Price Resources',
            'app_name': 'Agribot'
        },
        'soil_health_links': [
            ("Soil Health Card Portal", "https://soilhealth.dac.gov.in/"),
            ("ICAR Soil Testing", "https://www.icar.org.in/"),
        ],
        'market_price_links': [
            ("Agmarknet", "https://agmarknet.gov.in/"),
            ("e-NAM", "https://enam.gov.in/web/"),
        ]
    },
    'hindi': {
        'title': 'स्मार्ट खेती पोर्टल',
        'labels': {
            'language': 'भाषा',
            'state': 'राज्य',
            'district': 'जिला',
            'soil': 'मिट्टी का प्रकार',
            'season': 'मौसम',
            'submit': 'सुझाव प्राप्त करें',
            'select_state': 'राज्य चुनें',
            'select_district': 'जिला चुनें',
            'select_soil': 'मिट्टी का प्रकार चुनें',
            'select_season': 'मौसम चुनें',
            'fill_all': 'कृपया सभी फ़ील्ड भरें।',
            'processing': 'प्रसंस्करण...',
            'no_recommendation': 'कोई सुझाव नहीं मिला।',
            'error_fetching': 'सुझाव प्राप्त करने में त्रुटि।',
            'voice_prompt': 'क्या आप सुझाव सुनना चाहेंगे?',
            'soil_health_resources': 'मृदा स्वास्थ्य संसाधन',
            'market_price_resources': 'बाजार मूल्य संसाधन',
            'app_name': 'एग्रीबोट'
        },
        'soil_health_links': [
            ("मृदा स्वास्थ्य कार्ड पोर्टल", "https://soilhealth.dac.gov.in/"),
            ("आईसीएआर मृदा परीक्षण", "https://www.icar.org.in/"),
        ],
        'market_price_links': [
            ("एगमार्कनेट", "https://agmarknet.gov.in/"),
            ("ई-नाम", "https://enam.gov.in/web/"),
        ]
    }
}
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="{{ lang }}">
<head>
  <meta charset="UTF-8" />
  <title>{{ strings.title }}</title>
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <style>
    body {
      font-family: Arial, sans-serif;
      background: url('/static/background.jpg') no-repeat center center fixed;
      background-size: cover;
      margin: 0; padding: 20px;
      min-height: 100vh;
      position: relative;
      color: #2e7d32;
    }
    body::before {
      content: "";
      position: fixed;
      top:0; left:0; right:0; bottom:0;
      background-color: rgba(255, 255, 255, 0.85);
      z-index: -1;
    }
    .container {
      background: transparent;
      max-width: 700px;
      margin: auto;
      padding: 30px;
    }
    header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 25px;
    }
    .logo img {
      max-height: 70px;
    }
    .app-name {
      font-size: 1.9rem;
      font-weight: 700;
      font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    h1 {
      text-align: center;
      margin-top: 10px;
      margin-bottom: 30px;
      font-weight: 700;
    }
    label {
      font-weight: bold;
      margin-top: 12px;
      display: block;
      color: #2e7d32;
    }
    select,
    button {
      width: 100%;
      padding: 10px;
      margin-top: 6px;
      margin-bottom: 16px;
      border-radius: 6px;
      border: 1px solid #b2d8b2;
      font-size: 16px;
      font-weight: 600;
      color: #2e7d32;
      background: #f9fff9;
      transition: all 0.3s ease;
      box-sizing: border-box;
    }
    select:focus,
    button:hover {
      border-color: #388e3c;
      background: #def1de;
      outline: none;
      cursor: pointer;
    }
    button {
      background-color: #2e7d32;
      color: white;
      border: none;
      cursor: pointer;
    }
    button:hover {
      background-color: #246625;
    }
    #results {
      margin-top: 20px;
    }
    .card {
      background: #e8f5e9;
      border-left: 5px solid #66bb6a;
      padding: 15px 20px;
      border-radius: 8px;
      margin-bottom: 15px;
      box-shadow: 0 2px 6px rgba(0, 0, 0, 0.05);
    }
    .card b {
      font-size: 1.3rem;
      display: block;
      margin-bottom: 6px;
    }
    .resources {
      margin-bottom: 30px;
      padding: 15px 20px;
      background: #d9f1d9;
      border-left: 6px solid #66bb6a;
      border-radius: 8px;
      color: #2e7d32;
      font-size: 1rem;
    }
    .resources strong {
      display: block;
      margin-bottom: 8px;
      font-size: 1.15rem;
      font-weight: 700;
    }
    .resources a {
      margin-right: 16px;
      font-weight: 600;
      color: #196619;
      text-decoration: none;
    }
    .resources a:hover {
      text-decoration: underline;
    }
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div class="logo">
        <img src="/static/1000117149.jpg" alt="Agribot Logo" />
      </div>
      <div class="app-name">{{ strings.labels.app_name }}</div>
    </header>
    <h1>{{ strings.title }}</h1>
    <div class="resources">
      <strong>{{ strings.labels.soil_health_resources }}:</strong>
      {% for text, url in strings.soil_health_links %}
        <a href="{{ url }}" target="_blank">{{ text }}</a>
      {% endfor %}
      <strong>{{ strings.labels.market_price_resources }}:</strong>
      {% for text, url in strings.market_price_links %}
        <a href="{{ url }}" target="_blank">{{ text }}</a>
      {% endfor %}
    </div>
    <label for="lang">{{ strings.labels.language }}</label>
    <select id="lang" onchange="changeLang()">
      <option value="english" {% if lang == 'english' %}selected{% endif %}>English</option>
      <option value="hindi" {% if lang == 'hindi' %}selected{% endif %}>हिन्दी</option>
    </select>
    <label for="state">{{ strings.labels.state }}</label>
    <select id="state" onchange="populateDistricts()">
      <option value="">{{ strings.labels.select_state }}</option>
      {% for state in states %}
        <option>{{ state }}</option>
      {% endfor %}
    </select>
    <label for="district">{{ strings.labels.district }}</label>
    <select id="district">
      <option value="">{{ strings.labels.select_district }}</option>
    </select>
    <label for="soil">{{ strings.labels.soil }}</label>
    <select id="soil">
      <option value="">{{ strings.labels.select_soil }}</option>
      {% for soil in soils %}
        <option>{{ soil }}</option>
      {% endfor %}
    </select>
    <label for="season">{{ strings.labels.season }}</label>
    <select id="season">
      <option value="">{{ strings.labels.select_season }}</option>
      <option>Kharif</option><option>Rabi</option><option>Zaid</option>
    </select>
    <button type="button" onclick="getRecommendation()">{{ strings.labels.submit }}</button>
    <div id="results"></div>
  </div>
<script>
  const lang = "{{ lang }}";
  const strings = {{ strings_json | safe }};
  const stateDistrictMap = {{ state_district_json | safe }};
  const cropNameHindi = {{ crop_name_hindi_json | safe }};
  function changeLang() {
    window.location.href = '/?lang=' + document.getElementById('lang').value;
  }
  function populateDistricts() {
    let state = document.getElementById('state').value;
    let districtSelect = document.getElementById('district');
    districtSelect.innerHTML = `<option value="">${strings.labels.select_district}</option>`;
    if(state && stateDistrictMap[state]) {
      stateDistrictMap[state].forEach(district => {
        let option = document.createElement('option');
        option.value = district;
        option.textContent = district;
        districtSelect.appendChild(option);
      });
    }
  }
  async function getRecommendation() {
    let state = document.getElementById('state').value;
    let district = document.getElementById('district').value;
    let soil = document.getElementById('soil').value;
    let season = document.getElementById('season').value;
    if(!state || !district || !soil || !season) {
      alert(strings.labels.fill_all);
      return;
    }
    let resultsDiv = document.getElementById('results');
    resultsDiv.innerHTML = `<p>${strings.labels.processing}</p>`;
    const postData = { state, district, soil, season, lang };
    try {
      const response = await fetch('/api/recommend', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(postData)
      });
      const data = await response.json();
      if(data.error){
        resultsDiv.innerHTML = `<p>${data.error}</p>`;
        return;
      }
      if(data.length === 0){
        resultsDiv.innerHTML = `<p>${strings.labels.no_recommendation}</p>`;
        return;
      }
      let html = '';
      data.forEach(r => {
        let cropName = lang === 'hindi' ? (cropNameHindi[r.crop] || r.crop) : r.crop;
        html += `<div class="card">
          <b>${cropName} (${r.confidence}%)</b>
          <p>${lang === 'hindi' ? 'मौसम' : 'Season'}: ${r.info.Season}</p>
          <p>${lang === 'hindi' ? 'बाजार मूल्य' : 'Market Price'}: ${r.market_price}</p>
        </div>`;
      });
      resultsDiv.innerHTML = html;
      // Voice prompt with browser support check
      setTimeout(() => {
        if ('speechSynthesis' in window && confirm(strings.voice_prompt)) {
          const utterText = data.map(r => {
            const name = lang === 'hindi' ? (cropNameHindi[r.crop] || r.crop) : r.crop;
            return lang === 'hindi'
              ? `${name} ${r.confidence} प्रतिशत`
              : `${name} ${r.confidence} percent`;
          }).join(', ');
          const utterance = new SpeechSynthesisUtterance(utterText);
          utterance.lang = lang === 'hindi' ? 'hi-IN' : 'en-US';
          speechSynthesis.speak(utterance);
        } else if (!('speechSynthesis' in window)) {
          alert(lang === 'hindi' ? 'आपका ब्राउज़र आवाज़ समर्थन नहीं करता है।' : 'Your browser does not support speech synthesis.');
        }
      }, 300);
    } catch (e) {
      resultsDiv.innerHTML = `<p>${strings.labels.error_fetching}</p>`;
    }
  }
</script>
</body>
</html>
"""
from flask import request, jsonify, render_template_string
@app.route('/')
def index():
    lang = request.args.get('lang', 'english')
    if lang not in ['english','hindi']:
        lang = 'english'
    strings = LANG_STRINGS[lang]
    return render_template_string(
        HTML_TEMPLATE,
        lang=lang,
        strings=strings,
        strings_json=json.dumps(strings),
        states=all_states,
        soils=soil_types,
        state_district_json=json.dumps(state_district_map),
        crop_name_hindi_json=json.dumps(crop_name_hindi)
    )
@app.route('/api/recommend', methods=['POST'])
def api_recommend():
    data = request.json
    try:
        for key in ['state', 'district', 'soil', 'season', 'lang']:
            if key not in data or not data[key]:
                return jsonify(error=f"Missing field: {key}"), 400
        features = []
        for feat in ['state', 'district', 'season', 'soil']:
            le = feature_label_encoders[feat]
            val = data[feat]
            if val not in le.classes_:
                return jsonify(error=f"Unknown {feat} value: {val}"), 400
            features.append(le.transform([val])[0])
        probs = model.predict_proba([features])[0]
        classes = target_le.classes_
        top = sorted(zip(probs, classes), reverse=True)[:3]
        results = []
        for p, c in top:
            results.append({
                'crop': c,
                'confidence': int(p * 100),
                'info': {'Season': data['season'], 'Hindi': crop_name_hindi.get(c, c)},
                'market_price': "N/A"
            })
        return jsonify(results)
    except Exception as e:
        return jsonify(error=f"Internal server error: {str(e)}"), 500

    app.run(host='10.178.91.30', port=5000, debug=True)
