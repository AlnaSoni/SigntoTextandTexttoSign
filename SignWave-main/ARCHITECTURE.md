# SignWave Architecture & Setup Summary

## 🎯 Architecture Overview

```
┌────────────────────────────────────────────────────────────────┐
│                      SignWave Application                      │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              Flask Web Server (Port 5000)                │  │
│  │  ┌────────────────────────────────────────────────────┐  │  │
│  │  │  Landing Page Route (/)                            │  │  │
│  │  │  • About SignWave                                  │  │  │
│  │  │  • Navigation to features                          │  │  │
│  │  │  • Contact form                                    │  │  │
│  │  └────────────────────────────────────────────────────┘  │  │
│  │                                                          │  │
│  │  ┌────────────────────────────────────────────────────┐  │  │
│  │  │  Sign to Text Route (/sign-to-text)                │  │  │
│  │  │  ┌──────────────────────────────────────────────┐  │  │  │
│  │  │  │  Frontend (JavaScript)                       │  │  │  │
│  │  │  │  • Webcam capture                            │  │  │  │
│  │  │  │  • Frame encoding (base64)                   │  │  │  │
│  │  │  │  • Real-time display                         │  │  │  │
│  │  │  └──────────────────────────────────────────────┘  │  │  │
│  │  │         ↓ (POST /api/predict)                      │  │  │
│  │  │  ┌──────────────────────────────────────────────┐  │  │  │
│  │  │  │  Backend (sign_to_text_handler.py)           │  │  │  │
│  │  │  │  • Decode frame                              │  │  │  │
│  │  │  │  • Hand detection (MediaPipe)                │  │  │  │
│  │  │  │  • Hand skeleton extraction                  │  │  │  │
│  │  │  │  • ML prediction (Keras model)               │  │  │  │
│  │  │  │  • Spell suggestions (Enchant)               │  │  │  │
│  │  │  │  • Text accumulation                         │  │  │  │
│  │  │  └──────────────────────────────────────────────┘  │  │  │
│  │  │         ↓ (JSON response)                          │  │  │
│  │  │  ┌──────────────────────────────────────────────┐  │  │  │
│  │  │  │  Response to Frontend                        │  │  │  │
│  │  │  │  • Predicted character                       │  │  │  │
│  │  │  │  • Accumulated text                          │  │  │  │
│  │  │  │  • Spelling suggestions                      │  │  │  │
│  │  │  └──────────────────────────────────────────────┘  │  │  │
│  │  └────────────────────────────────────────────────────┘  │  │
│  │                                                            │  │
│  │  ┌────────────────────────────────────────────────────┐  │  │
│  │  │  Text to Sign Route (/text-to-sign)              │  │  │
│  │  │  • Redirects to http://127.0.0.1:5001            │  │  │
│  │  │  • Separate Flask app (Text-to-ASLP2)            │  │  │
│  │  └────────────────────────────────────────────────────┘  │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
        ↓
┌─────────────────────────────────────────────────────────────────┐
│                    External Services                            │
├─────────────────────────────────────────────────────────────────┤
│  • Machine Learning Model (cnn8grps_rad1_model.h5)             │
│  • Hand Detection (MediaPipe/cvzone)                           │
│  • Spell Checking (Enchant/Hunspell)                           │
│  • Web Browser (Chrome/Edge/Firefox)                           │
└─────────────────────────────────────────────────────────────────┘
```

## ✅ What Has Been Set Up

### 1. **Flask Application Structure** ✓
   - Main Flask app in `app.py`
   - Global handler instance (shared state)
   - RESTful API endpoints
   - Error handling and logging

### 2. **Routes Created** ✓
   - `GET /` - Landing page
   - `GET /sign-to-text` - Sign to Text interface
   - `GET /text-to-sign` - Redirect to Text to Sign
   - `POST /api/predict` - ML prediction endpoint
   - `GET /api/state` - Get current state

### 3. **Frontend Pages** ✓
   - `templates/index.html` - Landing page with Jinja2 template syntax
   - `templates/sign_to_text.html` - Sign to Text interface
   - Styled with CSS and optimized JavaScript

### 4. **Static Files** ✓
   - `static/css/index.css` - Landing page styles
   - `static/css/sign_to_text.css` - Sign to Text styles
   - `static/js/sign_to_text.js` - Client-side prediction logic

### 5. **Python Modules** ✓
   - `sign_to_text_handler.py` - Core ML prediction logic
   - Extracts from `final_pred.py` without Tkinter dependencies
   - Modular and API-friendly design

### 6. **Configuration & Documentation** ✓
   - `requirements.txt` - All dependencies listed
   - `README.md` - Full documentation
   - `QUICKSTART.md` - Quick start guide
   - `run.bat` - Windows launcher script

## 📊 Data Flow

### Sign to Text Prediction Flow:
```
1. User clicks "Start Camera"
   ↓
2. Browser requests camera access
   ↓
3. JavaScript captures frames every 500ms
   ↓
4. Frame encoded as base64 JPEG
   ↓
5. POST request to /api/predict with frame data
   ↓
6. Backend:
   a. Decode base64 image
   b. Detect hand using MediaPipe
   c. Extract hand landmarks (21 keypoints)
   d. Draw hand skeleton on canvas
   e. Preprocess image (400x400)
   f. Run through Keras model
   g. Apply classification rules
   h. Get predictions for top 2 classes
   i. Apply hand pose rules for disambiguation
   j. Get spell suggestions
   k. Update accumulated text
   ↓
7. Return JSON response:
   {
     "character": "A",
     "text": "HELLO",
     "suggestions": ["hello", "hell", "hallo"]
   }
   ↓
8. Frontend updates display:
   • Current character shown
   • Text area updated
   • Suggestions updated
   ↓
9. Loop continues until camera stopped
```

## 🔌 Integration Points

### With Sign-to-Text ML Model:
```
Sign-Language-To-Text-and-Speech-Conversion-main/
  ├── final_pred.py (Original Tkinter app)
  └── cnn8grps_rad1_model.h5 (Keras model) ← Used by handler
```

### With Text-to-Sign Flask App:
```
tts/Text-to-ASLP2-main/python_web/
  └── app.py (Separate Flask app on port 5001)
      ↑ Redirected from /text-to-sign route
```

## 🎛️ Configuration Points

### Port Configuration:
```python
# In app.py
app.run(debug=True, port=5000)  # Main app
# Text to Sign app should run on port 5001
```

### Model Loading:
```python
# In sign_to_text_handler.py
model_path = os.path.join(SIGN_TO_TEXT_DIR, 'cnn8grps_rad1_model.h5')
self.model = keras.models.load_model(model_path)
```

### Prediction Frequency:
```javascript
// In static/js/sign_to_text.js
predictionIntervalId = setInterval(captureAndPredict, 500); // 0.5 seconds
// Change 500 to speed up/slow down predictions
```

## 📋 File Dependencies

```
app.py
  ├── imports Flask
  ├── imports sign_to_text_handler
  ├── loads templates/index.html
  ├── loads templates/sign_to_text.html
  └── uses sign_to_text_handler.py

sign_to_text_handler.py
  ├── imports keras (loads model)
  ├── imports cvzone (hand detection)
  ├── imports enchant (spell checking)
  └── imports cv2, numpy, PIL

templates/index.html
  └── links to static/css/index.css

templates/sign_to_text.html
  ├── links to static/css/sign_to_text.css
  ├── links to static/js/sign_to_text.js
  └── posts to /api/predict

static/js/sign_to_text.js
  ├── accesses browser camera
  ├── sends frames to /api/predict
  └── displays predictions
```

## 🚀 Launch Sequence

```
1. User runs: python app.py
   OR: Double-clicks run.bat

2. Flask server starts on port 5000
   ✓ Templates directory created
   ✓ Static directory created
   ✓ App ready to accept requests

3. User visits http://127.0.0.1:5000/
   → Loads templates/index.html
   → Shows landing page with buttons

4. User clicks "Sign → Text"
   → Navigates to /sign-to-text
   → Loads sign_to_text.html
   → Shows webcam interface

5. User clicks "Start Camera"
   → Browser camera accessed
   → Frames sent to /api/predict
   → Predictions displayed in real-time

6. User clicks "Text → Sign"
   → Redirects to http://127.0.0.1:5001
   → Text-to-ASLP2 Flask app (must be running)
```

## ✨ Key Features Implemented

1. **Real-time Webcam Capture**
   - Browser-based camera access
   - No external dependencies
   - Works on all modern browsers

2. **Hand Detection & Recognition**
   - MediaPipe hand detection
   - 21-point hand landmark extraction
   - Skeleton visualization

3. **ML Prediction**
   - Keras model integration
   - Hand pose classification
   - Spelling suggestions with Enchant

4. **State Management**
   - Global handler instance
   - Text accumulation
   - Clear text functionality

5. **Responsive Design**
   - Works on desktop and tablet
   - Mobile-friendly layout
   - Touch-friendly buttons

6. **Error Handling**
   - Missing camera handling
   - Model loading failures
   - Network error recovery

## 📌 Next Steps for Users

1. **Install dependencies:** `pip install -r requirements.txt`
2. **Ensure model file exists** in Sign-Language-To-Text folder
3. **Run the app:** `python app.py` or `run.bat`
4. **Access:** http://127.0.0.1:5000/
5. **Test features** and provide feedback

## 🎓 For Developers

Want to extend SignWave? Check out:
- `README.md` for detailed API documentation
- `sign_to_text_handler.py` for ML logic modifications
- `static/js/sign_to_text.js` for frontend customizations
- `templates/` for adding new pages

---

**Version:** 1.0  
**Created:** 2025  
**Status:** ✅ Ready to Deploy
