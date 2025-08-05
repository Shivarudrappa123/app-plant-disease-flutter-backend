from flask import Flask, request, jsonify
from plant_disease_prediction import PlantDiseasePredictor
from werkzeug.utils import secure_filename
import os
from datetime import datetime
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Configure upload folder
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# Configure allowed extensions
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

# Dictionary mapping class indices to disease names
DISEASE_CLASSES = {
    0: "Pepper Bell Bacterial Spot",
    1: "Pepper Bell Healthy",
    2: "Potato Early Blight",
    3: "Potato Healthy",
    4: "Potato Late Blight",
    5: "Tomato Bacterial Spot",
    6: "Tomato Early Blight",
    7: "Tomato Healthy",
    8: "Tomato Late Blight",
    9: "Tomato Leaf Mold",
    10: "Tomato Septoria Leaf Spot",
    11: "Tomato Spider Mites",
    12: "Tomato Target Spot",
    13: "Tomato Mosaic Virus",
    14: "Tomato Yellow Leaf Curl Virus"
}

# Dictionary containing detailed solutions for each disease
DISEASE_SOLUTIONS = {
    "Pepper Bell Bacterial Spot": {
        "chemical_control": [
            "Apply copper-based bactericides",
            "Use streptomycin sprays (where legally permitted)"
        ],
        "cultural_control": [
            "Rotate crops for 2-3 years",
            "Use disease-free seeds and transplants",
            "Avoid overhead irrigation",
            "Remove and destroy infected plant debris"
        ],
        "preventive_measures": [
            "Maintain proper plant spacing for good air circulation",
            "Avoid working with plants when they're wet",
            "Use resistant varieties when available"
        ]
    },
    "Potato Early Blight": {
        "chemical_control": [
            "Apply fungicides containing chlorothalonil",
            "Use copper-based fungicides",
            "Alternate between different fungicide groups"
        ],
        "cultural_control": [
            "Remove infected leaves and destroy them",
            "Practice crop rotation",
            "Maintain proper plant nutrition"
        ],
        "preventive_measures": [
            "Space plants properly",
            "Mulch around plants",
            "Water at the base of plants"
        ]
    },
    "Potato Late Blight": {
        "chemical_control": [
            "Apply protective fungicides (mancozeb, chlorothalonil)",
            "Use systemic fungicides in severe cases",
            "Treat seed potatoes with fungicide before planting"
        ],
        "cultural_control": [
            "Destroy all infected plants and tubers",
            "Hill soil around plants",
            "Harvest tubers when vines are dead"
        ],
        "preventive_measures": [
            "Plant resistant varieties",
            "Improve field drainage",
            "Monitor weather conditions"
        ]
    },
    "Tomato Bacterial Spot": {
        "chemical_control": [
            "Apply copper-based bactericides",
            "Use disease-control biofungicides"
        ],
        "cultural_control": [
            "Remove infected plants",
            "Avoid overhead irrigation",
            "Practice crop rotation"
        ],
        "preventive_measures": [
            "Use disease-free seeds",
            "Maintain proper spacing",
            "Keep foliage dry"
        ]
    },
    "Tomato Early Blight": {
        "chemical_control": [
            "Apply fungicides (chlorothalonil, mancozeb)",
            "Use copper-based products"
        ],
        "cultural_control": [
            "Remove lower infected leaves",
            "Maintain adequate nutrition",
            "Provide good air circulation"
        ],
        "preventive_measures": [
            "Mulch around plants",
            "Stake or cage plants",
            "Water at the base of plants"
        ]
    },
    "Tomato Late Blight": {
        "chemical_control": [
            "Apply preventive fungicides",
            "Use systemic fungicides when disease pressure is high"
        ],
        "cultural_control": [
            "Remove and destroy infected plants",
            "Improve drainage",
            "Space plants properly"
        ],
        "preventive_measures": [
            "Monitor weather conditions",
            "Use resistant varieties",
            "Avoid overhead irrigation"
        ]
    },
    "Tomato Leaf Mold": {
        "chemical_control": [
            "Apply fungicides (chlorothalonil)",
            "Use copper-based products"
        ],
        "cultural_control": [
            "Improve greenhouse ventilation",
            "Remove infected leaves",
            "Reduce humidity"
        ],
        "preventive_measures": [
            "Space plants properly",
            "Avoid leaf wetness",
            "Maintain good air circulation"
        ]
    },
    "Tomato Septoria Leaf Spot": {
        "chemical_control": [
            "Apply fungicides (chlorothalonil, copper)",
            "Use organic fungicides"
        ],
        "cultural_control": [
            "Remove infected leaves",
            "Practice crop rotation",
            "Avoid overhead watering"
        ],
        "preventive_measures": [
            "Mulch around plants",
            "Space plants properly",
            "Keep garden free of weeds"
        ]
    },
    "Tomato Spider Mites": {
        "chemical_control": [
            "Apply miticides",
            "Use insecticidal soaps",
            "Apply neem oil"
        ],
        "cultural_control": [
            "Increase humidity",
            "Remove heavily infested leaves",
            "Use strong water sprays"
        ],
        "preventive_measures": [
            "Monitor plants regularly",
            "Maintain plant vigor",
            "Introduce beneficial predators"
        ]
    },
    "Tomato Target Spot": {
        "chemical_control": [
            "Apply fungicides (azoxystrobin)",
            "Use copper-based products"
        ],
        "cultural_control": [
            "Remove infected leaves",
            "Improve air circulation",
            "Avoid overhead irrigation"
        ],
        "preventive_measures": [
            "Space plants properly",
            "Maintain proper nutrition",
            "Practice crop rotation"
        ]
    },
    "Tomato Mosaic Virus": {
        "management": [
            "Remove and destroy infected plants",
            "Control weed hosts",
            "Use virus-resistant varieties"
        ],
        "preventive_measures": [
            "Use certified disease-free seeds",
            "Disinfect tools and hands",
            "Control insects that spread the virus"
        ]
    },
    "Tomato Yellow Leaf Curl Virus": {
        "management": [
            "Remove and destroy infected plants",
            "Control whitefly populations",
            "Use resistant varieties"
        ],
        "preventive_measures": [
            "Use reflective mulches",
            "Install insect screens",
            "Plant early in the season"
        ]
    }
}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_recommendations(disease_name):
    if "Healthy" in disease_name:
        return {
            "status": "healthy",
            "general_care": [
                "Continue regular watering schedule",
                "Maintain proper fertilization",
                "Monitor for any signs of stress",
                "Ensure good air circulation",
                "Regular pruning as needed"
            ]
        }
    else:
        return DISEASE_SOLUTIONS.get(disease_name, {
            "chemical_control": ["Consult local agricultural expert for specific treatment"],
            "cultural_control": ["Remove affected plants", "Improve growing conditions"],
            "preventive_measures": ["Practice crop rotation", "Maintain plant hygiene"]
        })

# Initialize the predictor
try:
    predictor = PlantDiseasePredictor(model_path='best_model.h5')
except Exception as e:
    print(f"Error initializing predictor: {str(e)}")
    predictor = None

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/predict', methods=['POST'])
def predict():
    """Endpoint for plant disease prediction"""
    try:
        # Check if predictor is initialized
        if predictor is None:
            return jsonify({
                'error': 'Model not initialized properly'
            }), 500

        # Check if image was uploaded
        if 'image' not in request.files:
            return jsonify({
                'error': 'No image uploaded'
            }), 400

        file = request.files['image']

        # Check if a file was selected
        if file.filename == '':
            return jsonify({
                'error': 'No file selected'
            }), 400

        # Check file extension
        if not allowed_file(file.filename):
            return jsonify({
                'error': 'Invalid file type. Allowed types: ' + ', '.join(ALLOWED_EXTENSIONS)
            }), 400

        # Save the file
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{timestamp}_{filename}"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)

        # Make prediction
        result = predictor.predict(filepath)

        # Check for prediction errors
        if 'error' in result:
            return jsonify({
                'error': f"Prediction error: {result['error']}"
            }), 500

        # Get prediction results
        predicted_class = result['class']
        confidence = result['confidence'] * 100
        disease_name = DISEASE_CLASSES.get(predicted_class, "Unknown Disease")
        solutions = get_recommendations(disease_name)

        # Create response
        response = {
            'disease': disease_name,
            'confidence': float(confidence),
            'solutions': solutions,
            'timestamp': datetime.now().isoformat()
        }

        # Clean up - remove uploaded file
        try:
            os.remove(filepath)
        except:
            pass  # Ignore cleanup errors

        return jsonify(response)

    except Exception as e:
        return jsonify({
            'error': f'Server error: {str(e)}'
        }), 500

@app.route('/diseases', methods=['GET'])
def get_diseases():
    """Endpoint to get list of all diseases"""
    return jsonify({
        'diseases': list(DISEASE_CLASSES.values())
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5030, debug=True) 