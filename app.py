
import os
import json
import numpy as np
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.utils import secure_filename
from PIL import Image
import tensorflow as tf

# Get the base directory (where app.py is located)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Initialize Flask app with explicit template and static folders (use absolute paths)
app = Flask(__name__, 
            template_folder=os.path.join(BASE_DIR, 'templates'),
            static_folder=os.path.join(BASE_DIR, 'static'))
app.secret_key = 'skin_disease_detection_secret_key'

# Add url_encode filter to Jinja environment
@app.template_filter('urlencode')
def urlencode_filter(s):
    from urllib.parse import quote
    return quote(str(s)) if s else ''

# Configuration
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Create upload folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Skin disease classes
CLASS_NAMES = [
    'Actinic keratosis',
    'Atopic Dermatitis',
    'Benign keratosis',
    'Dermatofibroma',
    'Melanocytic nevus',
    'Melanoma',
    'Squamous cell carcinoma',
    'Tinea Ringworm Candidiasis',
    'Vascular lesion'
]

# Severity mapping based on disease type
SEVERITY_MAP = {
    'Actinic keratosis': 'Medium',
    'Atopic Dermatitis': 'Low',
    'Benign keratosis': 'Low',
    'Dermatofibroma': 'Low',
    'Melanocytic nevus': 'Low',
    'Melanoma': 'High',
    'Squamous cell carcinoma': 'High',
    'Tinea Ringworm Candidiasis': 'Low',
    'Vascular lesion': 'Low'
}

# Skin care tips based on disease type
SKIN_CARE_TIPS = {
    'Actinic keratosis': [
        'Apply broad-spectrum sunscreen (SPF 30+) daily, even on cloudy days',
        'Wear protective clothing, wide-brimmed hats, and sunglasses when outdoors',
        'Avoid peak sun hours (10 AM - 4 PM) when UV radiation is strongest',
        'Schedule regular skin examinations with a dermatologist',
        'Consider using topical retinoids as prescribed by your doctor',
        'Keep the affected area moisturized to prevent cracking'
    ],
    'Atopic Dermatitis': [
        'Moisturize your skin at least twice daily with fragrance-free creams',
        'Take short, lukewarm baths or showers (avoid hot water)',
        'Use gentle, fragrance-free soaps and detergents',
        'Identify and avoid triggers like certain foods, dust, or stress',
        'Wear soft, breathable fabrics like cotton',
        'Keep fingernails short to prevent scratching damage',
        'Use a humidifier in dry environments'
    ],
    'Benign keratosis': [
        'Keep the area clean and dry to prevent irritation',
        'Avoid picking, scratching, or rubbing the growth',
        'Apply moisturizer to prevent dryness and cracking',
        'Protect from sun exposure with sunscreen and clothing',
        'Monitor for any changes in size, color, or texture',
        'Consult a dermatologist if the growth becomes painful or bleeds'
    ],
    'Dermatofibroma': [
        'Avoid trauma or injury to the affected area',
        'Keep the skin moisturized to prevent dryness',
        'Protect from excessive sun exposure',
        'Do not attempt to remove or squeeze the bump',
        'Monitor for any changes in size or appearance',
        'Consult a dermatologist if you notice rapid changes'
    ],
    'Melanocytic nevus': [
        'Perform regular self-examinations using the ABCDE rule (Asymmetry, Border, Color, Diameter, Evolution)',
        'Protect from sun exposure with SPF 30+ sunscreen',
        'Avoid tanning beds and excessive UV exposure',
        'Monitor for any changes in size, shape, or color',
        'Keep the area clean and avoid irritation',
        'Schedule annual skin checks with a dermatologist'
    ],
    'Melanoma': [
        'Seek immediate medical attention from a dermatologist or oncologist',
        'Avoid all sun exposure and use high SPF sunscreen (50+)',
        'Wear protective clothing and wide-brimmed hats',
        'Perform monthly self-examinations of all moles',
        'Keep all follow-up appointments with your healthcare team',
        'Maintain a healthy diet rich in antioxidants',
        'Stay hydrated and get adequate rest to support immune function'
    ],
    'Squamous cell carcinoma': [
        'Consult a dermatologist immediately for proper treatment',
        'Avoid sun exposure and use broad-spectrum sunscreen daily',
        'Wear protective clothing and seek shade when outdoors',
        'Do not pick at or scratch the affected area',
        'Keep the wound clean and follow wound care instructions',
        'Attend all scheduled follow-up appointments',
        'Consider lifestyle changes to reduce risk factors'
    ],
    'Tinea Ringworm Candidiasis': [
        'Keep the affected area clean and dry',
        'Apply antifungal cream as prescribed by your doctor',
        'Avoid sharing personal items like towels and clothing',
        'Wear loose-fitting, breathable clothing',
        'Change socks and underwear daily',
        'Wash hands thoroughly after touching the affected area',
        'Complete the full course of antifungal treatment'
    ],
    'Vascular lesion': [
        'Protect the area from trauma and injury',
        'Keep the skin moisturized and healthy',
        'Avoid excessive sun exposure',
        'Monitor for any changes in size or appearance',
        'Consult a dermatologist for proper evaluation',
        'Follow your doctor\'s recommendations for treatment'
    ]
}

# Load the model
MODEL_PATH = os.path.join(BASE_DIR, '..', 'last_skin_pred.h5')
try:
    model = tf.keras.models.load_model(MODEL_PATH)
    print("Model loaded successfully!")
except Exception as e:
    print(f"Error loading model: {e}")
    model = None


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def is_valid_image(file_path):
    """Verify that the file is a valid image"""
    try:
        img = Image.open(file_path)
        img.verify()  # Verify it's a valid image
        return True
    except Exception:
        return False

def is_skin_related(prediction_probs, image_path, threshold=0.4):
    """Check if the image is likely related to skin disease based on prediction confidence and skin color analysis"""
    # If the highest confidence is below threshold, it might not be a skin image
    max_confidence = float(np.max(prediction_probs))
    
    # Additional check: analyze image for skin-like colors
    try:
        img = Image.open(image_path).convert('RGB')
        img_array = np.array(img)
        
        # Check for skin-tone colors (RGB ranges for typical skin tones)
        # Skin tones typically have: R > G > B, with specific ranges
        r, g, b = img_array[:,:,0], img_array[:,:,1], img_array[:,:,2]
        
        # Count pixels that look like skin tones
        skin_pixels = np.sum(
            (r > 95) & (g > 40) & (b > 20) &
            (r > g) & (r > b) &
            (np.abs(r.astype(int) - g.astype(int)) > 15) &
            (r > 100) & (g > 60) & (b > 50)
        )
        total_pixels = img_array.shape[0] * img_array.shape[1]
        skin_ratio = skin_pixels / total_pixels
        
        # If less than 5% of pixels look like skin, it's probably not a skin image
        if skin_ratio < 0.05:
            return False
    except Exception:
        pass  # If image analysis fails, rely on confidence threshold
    
    return max_confidence >= threshold

def preprocess_image(image_path, target_size=(224, 224)):
    """Preprocess image for model prediction"""
    img = Image.open(image_path).convert('RGB')
    img = img.resize(target_size)
    img_array = np.array(img) / 255.0
    img_array = np.expand_dims(img_array, axis=0)
    return img_array

def get_severity(disease_name, confidence):
    """Determine severity based on disease and confidence"""
    base_severity = SEVERITY_MAP.get(disease_name, 'Low')
    
    # Increase severity for high confidence on serious diseases
    if disease_name in ['Melanoma', 'Squamous cell carcinoma'] and confidence > 0.8:
        return 'High'
    elif disease_name in ['Melanoma', 'Squamous cell carcinoma'] and confidence > 0.5:
        return 'Medium'
    
    return base_severity

@app.route('/')
def home():
    """Home page"""
    return render_template('index.html')

@app.route('/debug')
def debug():
    """Debug route to check configuration"""
    return f"""
    <h1>Debug Info</h1>
    <p>Current directory: {os.getcwd()}</p>
    <p>Base directory: {BASE_DIR}</p>
    <p>Template folder: {app.template_folder}</p>
    <p>Static folder: {app.static_folder}</p>
    <p>Upload folder: {app.config['UPLOAD_FOLDER']}</p>
    <p>Model path: {MODEL_PATH}</p>
    <p>Model loaded: {model is not None}</p>
    <p>Template exists: {os.path.exists(os.path.join(BASE_DIR, 'templates', 'index.html'))}</p>
    """

@app.route('/detect')
def detect():
    """Disease detection page"""
    return render_template('detect.html')

@app.route('/predict', methods=['POST'])
def predict():
    """Handle image upload and prediction"""
    if 'file' not in request.files:
        flash('No file uploaded', 'error')
        return redirect(url_for('detect'))
    
    file = request.files['file']
    
    if file.filename == '':
        flash('No file selected', 'error')
        return redirect(url_for('detect'))
    
    if file and allowed_file(file.filename):
        # Save uploaded file
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_filename = f"{timestamp}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(filepath)
        
        # Validate that the file is a valid image
        if not is_valid_image(filepath):
            os.remove(filepath)  # Remove invalid file
            flash('Invalid image file. Please upload a valid image (JPG, PNG, GIF).', 'error')
            return redirect(url_for('detect'))
        
        # Make prediction
        if model is not None:
            try:
                img_array = preprocess_image(filepath)
                predictions = model.predict(img_array)
                predicted_class = np.argmax(predictions[0])
                confidence = float(predictions[0][predicted_class])
                
                # Check if the image is likely related to skin disease
                if not is_skin_related(predictions[0], filepath):
                    os.remove(filepath)  # Remove non-skin image
                    flash('⚠️ The uploaded image does not appear to be related to skin disease. Please upload a clear image of a skin condition (e.g., rash, mole, lesion, or other skin abnormalities).', 'error')
                    return redirect(url_for('detect'))
                
                disease_name = CLASS_NAMES[predicted_class]
                severity = get_severity(disease_name, confidence)
                skin_care_tips = SKIN_CARE_TIPS.get(disease_name, [])
                
                # Save prediction to history
                history_file = os.path.join(BASE_DIR, 'prediction_history.json')
                predictions = []
                
                if os.path.exists(history_file):
                    try:
                        with open(history_file, 'r') as f:
                            predictions = json.load(f)
                    except:
                        predictions = []
                
                # Add new prediction
                new_prediction = {
                    'image': unique_filename,
                    'disease': disease_name,
                    'confidence': round(confidence * 100, 2),
                    'severity': severity,
                    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }
                predictions.append(new_prediction)
                
                # Save updated predictions
                with open(history_file, 'w') as f:
                    json.dump(predictions, f, indent=4)
                
                return render_template('result.html',
                                     image=unique_filename,
                                     disease=disease_name,
                                     confidence=round(confidence * 100, 2),
                                     severity=severity,
                                     skin_care_tips=skin_care_tips)
            except Exception as e:
                flash(f'Error during prediction: {str(e)}', 'error')
                return redirect(url_for('detect'))
        else:
            flash('Model not loaded. Please check model file.', 'error')
            return redirect(url_for('detect'))
    else:
        flash('Invalid file type. Please upload an image file (JPG, PNG, GIF).', 'error')
        return redirect(url_for('detect'))


@app.route('/history')
def history():
    """View prediction history"""
    history_file = os.path.join(BASE_DIR, 'prediction_history.json')
    predictions = []
    
    if os.path.exists(history_file):
        try:
            with open(history_file, 'r') as f:
                predictions = json.load(f)
        except:
            predictions = []
    
    # Calculate statistics
    total_predictions = len(predictions)
    diseases_count = {}
    for pred in predictions:
        disease = pred.get('disease', 'Unknown')
        diseases_count[disease] = diseases_count.get(disease, 0) + 1
    
    return render_template('history.html', 
                         predictions=predictions,
                         total_predictions=total_predictions,
                         diseases_count=diseases_count)

@app.route('/delete_prediction', methods=['POST'])
def delete_prediction():
    """Delete a prediction from history"""
    try:
        data = request.get_json()
        image_name = data.get('image')
        
        if not image_name:
            return jsonify({'success': False, 'message': 'No image name provided'}), 400
        
        history_file = os.path.join(BASE_DIR, 'prediction_history.json')
        
        if os.path.exists(history_file):
            with open(history_file, 'r') as f:
                predictions = json.load(f)
            
            # Find and remove the prediction
            predictions = [p for p in predictions if p.get('image') != image_name]
            
            # Save updated predictions
            with open(history_file, 'w') as f:
                json.dump(predictions, f, indent=4)
            
            # Delete the image file
            image_path = os.path.join(app.config['UPLOAD_FOLDER'], image_name)
            if os.path.exists(image_path):
                os.remove(image_path)
            
            return jsonify({'success': True, 'message': 'Prediction deleted successfully'})
        else:
            return jsonify({'success': False, 'message': 'History file not found'}), 404
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/dermatologist')
def dermatologist():
    """Find dermatologist page"""
    # Get user's location from request parameters if available
    user_location = request.args.get('location', '')
    
    # Check if location contains coordinates (lat, lng format)
    coords = None
    if user_location and ',' in user_location:
        try:
            parts = user_location.split(',')
            if len(parts) == 2:
                lat = float(parts[0].strip())
                lng = float(parts[1].strip())
                # Check if these look like valid coordinates (lat: -90 to 90, lng: -180 to 180)
                if -90 <= lat <= 90 and -180 <= lng <= 180:
                    coords = f"{lat},{lng}"
        except:
            pass
    
    return render_template('dermatologist.html', 
                         location=user_location,
                         coords=coords)

@app.route('/search_dermatologists', methods=['POST'])
def search_dermatologists():
    """Search for nearby dermatologists"""
    location = request.form.get('location', '')
    
    # Check if location contains coordinates (lat, lng format)
    coords = None
    if location and ',' in location:
        try:
            parts = location.split(',')
            if len(parts) == 2:
                lat = float(parts[0].strip())
                lng = float(parts[1].strip())
                # Check if these look like valid coordinates (lat: -90 to 90, lng: -180 to 180)
                if -90 <= lat <= 90 and -180 <= lng <= 180:
                    coords = f"{lat},{lng}"
        except:
            pass
    
    # Return the template with location for Google Maps integration
    return render_template('dermatologist.html', 
                         location=location, 
                         dermatologists=None,
                         coords=coords)

@app.errorhandler(404)
def page_not_found(e):
    return "<h1>404 - Page Not Found</h1><p>Template folder: {}</p><p>Static folder: {}</p>".format(
        app.template_folder, app.static_folder), 404

if __name__ == '__main__':
    print(f"Running from: {os.getcwd()}")
    print(f"Base directory: {BASE_DIR}")
    print(f"Template folder: {app.template_folder}")
    print(f"Static folder: {app.static_folder}")
    app.run(debug=True, host='0.0.0.0', port=5500)
