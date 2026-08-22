# Smart Dermatology - Skin Disease Detection System

A web-based application for detecting skin diseases using deep learning (CNN model).

## Features

- **Image Upload**: Upload skin images for analysis
- **AI Prediction**: Uses CNN model to predict skin disease
- **Confidence Score**: Shows prediction confidence percentage
- **Severity Level**: Displays severity (Low/Medium/High)
- **Progress Tracking**: History of all predictions
- **Find Dermatologist**: Search for nearby dermatologists

## Tech Stack

- **Backend**: Python Flask
- **Frontend**: HTML, CSS, JavaScript
- **ML Model**: TensorFlow/Keras CNN

## Supported Skin Conditions

1. Actinic keratosis
2. Atopic Dermatitis
3. Benign keratosis
4. Dermatofibroma
5. Melanocytic nevus
6. Melanoma
7. Squamous cell carcinoma
8. Tinea Ringworm Candidiasis
9. Vascular lesion

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python app.py
```

3. Open browser at: `http://localhost:5000`

## Project Structure

```
app/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── templates/             # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── detect.html
│   ├── result.html
│   ├── history.html
│   └── dermatologist.html
├── static/                # Static files
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── script.js
│   └── uploads/          # Uploaded images
└── prediction_history.json
```

## Usage

### Home Page
- View project information
- Navigate to different sections

### Detect Disease
1. Click "Detect Disease" in navigation
2. Upload a skin image (JPG, PNG, GIF)
3. Click "Analyze Image"
4. View prediction results

### Progress Tracking
- View all past predictions
- See disease, confidence, and severity
- Track changes over time

### Find Dermatologist
1. Enter your location
2. View nearby dermatologists
3. Get contact information

## Disclaimer

This is a demo application for educational purposes. 
The predictions are AI-generated and should NOT be considered as medical advice.
Please consult a qualified dermatologist for proper diagnosis and treatment.

## License

MIT License
