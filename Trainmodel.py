import pandas as pd
import pickle
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split

crops_data = {
    'Rice': {
        'States': {
            'West Bengal': ['Burdwan', 'Murshidabad', 'Hooghly', 'Nadia', 'Cooch Behar', 'Birbhum'],
            'Uttar Pradesh': ['Varanasi', 'Gorakhpur', 'Prayagraj', 'Bareilly', 'Ghaziabad','Lakhimpur Khere'],
            'Punjab': ['Amritsar', 'Ludhiana', 'Patiala', 'Firozpur', 'Sangrur'],
            'Bihar': ['Patna', 'Nalanda', 'Purnia', 'Bhagalpur', 'Darbhanga'],
            'Andhra Pradesh': ['East Godavari', 'West Godavari', 'Nellore', 'Krishna', 'Guntur'],
            'Chhattisgarh': ['Raipur', 'Durg', 'Bilaspur', 'Korba'],
            'Odisha': ['Cuttack', 'Sambalpur', 'Mayurbhanj', 'Balasore'],
            'Tamil Nadu': ['Thanjavur', 'Tiruvarur', 'Nagapattinam'],
            'Kerala': ['Alappuzha', 'Kuttanad region']
        },
        'Season': ['Kharif', 'Rabi', 'Zaid']
    },
    'Wheat': {
        'States': {
            'Punjab': ['Ludhiana', 'Patiala', 'Sangrur', 'Gurdaspur'],
            'Haryana': ['Karnal', 'Kurukshetra', 'Hisar', 'Ambala'],
            'Uttar Pradesh': ['Meerut', 'Kanpur', 'Allahabad (Prayagraj)', 'Bareilly', 'Agra'],
            'Madhya Pradesh': ['Sehore', 'Vidisha', 'Ujjain', 'Indore', 'Hoshangabad'],
            'Rajasthan': ['Jaipur', 'Kota', 'Bharatpur'],
            'Bihar': ['Patna', 'Nalanda'],
            'Gujarat': ['Rajkot', 'Junagadh']
        },
        'Season': ['Rabi']
    },
    'Maize': {
        'States': {
            'Bihar': ['Purnia', 'Begusarai', 'Darbhanga'],
            'Karnataka': ['Hassan', 'Belgaum', 'Raichur'],
            'Andhra Pradesh': ['Nellore', 'Vizianagaram', 'Srikakulam'],
            'Madhya Pradesh': ['Chhindwara', 'Khandwa', 'Indore'],
            'Uttar Pradesh': ['Varanasi', 'Gorakhpur'],
            'Rajasthan': ['Udaipur', 'Dungarpur'],
            'Tamil Nadu': ['Salem', 'Coimbatore']
        },
        'Season': ['Kharif', 'Rabi', 'Zaid']
    },
    'Cotton': {
        'States': {
            'Maharashtra': ['Nagpur', 'Akola', 'Amravati', 'Yavatmal'],
            'Gujarat': ['Rajkot', 'Surat', 'Bhavnagar', 'Junagadh'],
            'Telangana': ['Warangal', 'Adilabad', 'Karimnagar'],
            'Andhra Pradesh': ['Guntur', 'Krishna'],
            'Punjab': ['Bathinda', 'Mansa', 'Muktsar'],
            'Haryana': ['Hisar', 'Sirsa'],
            'Madhya Pradesh': ['Khandwa', 'Khargone'],
            'Tamil Nadu': ['Coimbatore', 'Salem']
        },
        'Season': ['Kharif', 'Rabi']
    },
    'Sugarcane': {
        'States': {
            'Uttar Pradesh': ['Meerut', 'Muzaffarnagar', 'Bijnor', 'Saharanpur',"Lakhimpur Khere"],
            'Maharashtra': ['Pune', 'Kolhapur', 'Satara', 'Ahmednagar'],
            'Karnataka': ['Belagavi', 'Mandya', 'Bagalkot'],
            'Tamil Nadu': ['Erode', 'Coimbatore', 'Cuddalore'],
            'Bihar': ['West Champaran', 'East Champaran', 'Samastipur'],
            'Andhra Pradesh': ['Nellore', 'Guntur'],
            'Haryana': ['Karnal', 'Rohtak']
        },
        'Season': ['Kharif', 'Rabi', 'Zaid']
    },
    'Soybean': {
        'States': {
            'Madhya Pradesh': ['Ujjain', 'Dewas', 'Sehore', 'Indore'],
            'Maharashtra': ['Nagpur', 'Amravati', 'Akola', 'Latur'],
            'Rajasthan': ['Kota', 'Jhalawar', 'Baran'],
            'Chhattisgarh': ['Raipur', 'Durg', 'Bilaspur']
        },
        'Season': ['Kharif']
    },
    'Tea': {
        'States': {
            'Assam': ['Dibrugarh', 'Tinsukia', 'Golaghat', 'Sonitpur'],
            'West Bengal': ['Darjeeling', 'Jalpaiguri', 'Alipurduar'],
            'Tamil Nadu': ['Nilgiris', 'Coimbatore'],
            'Kerala': ['Wayanad', 'Idukki', 'Kottayam']
        },
        'Season': ['Kharif', 'Rabi', 'Zaid']
    }
}


# Define soil types (example soil types)
soil_types = ['Clay', 'Sandy', 'Loam', 'Black Cotton', 'Red', 'Alluvial']

def generate_categorical_data(crops_db, soil_types):
    rows = []
    for crop, info in crops_db.items():
        seasons = info['Season']
        for state, districts in info['States'].items():
            for district in districts:
                for season in seasons:
                    for soil in soil_types:
                        rows.append({
                            'crop': crop,
                            'state': state,
                            'district': district,
                            'season': season,
                            'soil': soil
                        })
    return pd.DataFrame(rows)

df = generate_categorical_data(crops_data, soil_types)

# Encode categorical features
label_encoders = {}
features = ['state', 'district', 'season', 'soil']
for col in features:
    le = LabelEncoder()
    df[col] = le.fit_transform(df[col])
    label_encoders[col] = le

# Encode target variable
target_le = LabelEncoder()
y = target_le.fit_transform(df['crop'])

X = df[features]

# Train/test split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

model = RandomForestClassifier(random_state=42)
model.fit(X_train, y_train)

print(f"Training Accuracy: {model.score(X_train, y_train):.3f}")
print(f"Testing Accuracy: {model.score(X_test, y_test):.3f}")

# Save the model and encoders
with open('crop_model.pkl', 'wb') as f:
    pickle.dump(model, f)
with open('target_label_encoder.pkl', 'wb') as f:
    pickle.dump(target_le, f)
with open('feature_label_encoders.pkl', 'wb') as f:
    pickle.dump(label_encoders, f)
