# SignWave - Quick Start Guide

## 🚀 Get Started in 5 Minutes

### 1. **Install Dependencies**
Open PowerShell in the `SignWave-main` folder and run:
```bash
pip install -r requirements.txt
```

### 2. **Start the Application**
```bash
python app.py
```

You should see:
```
============================================================
SignWave Flask Application Started
============================================================

Access the application at:
  Landing Page:  http://127.0.0.1:5000/
  Sign to Text:  http://127.0.0.1:5000/sign-to-text
  Text to Sign:  http://127.0.0.1:5001 (separate app)
============================================================
```

### 3. **Open in Browser**
- Go to: **http://127.0.0.1:5000/**
- You should see the SignWave landing page

### 4. **Test Sign to Text**
- Click **"Sign → Text"** button
- Allow camera access when prompted
- Click **"Start Camera"**
- Make sign language gestures in front of camera
- Watch as text appears in the output box

### 5. **Test Text to Sign**
- Click **"Text → Sign"** button
- This redirects to the Text-to-ASLP2 Flask application (must be running separately)

## 🛠️ Setup with Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the app
python app.py
```

## ⚠️ Important Requirements

1. **Model File Required**
   - Place `cnn8grps_rad1_model.h5` in:
   ```
   ../Sign-Language-To-Text-and-Speech-Conversion-main/
   ```

2. **Webcam Access**
   - Browser must have camera permission
   - No other app should be using the camera

3. **Dictionary Support (Windows)**
   If spelling suggestions don't work:
   ```bash
   pip install pyenchant
   # Then download Hunspell from hunspell.github.io
   ```

## 📁 Project Structure
```
SignWave-main/
├── app.py                 ← Main Flask app
├── sign_to_text_handler.py ← ML prediction logic
├── requirements.txt       ← Dependencies
├── templates/             ← HTML files
│   ├── index.html        ← Landing page
│   └── sign_to_text.html ← Sign-to-text interface
└── static/               ← CSS & JavaScript
    ├── css/
    │   ├── index.css
    │   └── sign_to_text.css
    └── js/
        └── sign_to_text.js
```

## 🌐 Default Ports
- **Main App (Flask):** Port 5000
- **Text-to-Sign (separate Flask):** Port 5001

To change ports, edit `app.py`:
```python
app.run(debug=True, port=8000)  # Change 8000 to desired port
```

## 🐛 Common Issues

### **Problem: "Module not found" errors**
```bash
pip install -r requirements.txt --upgrade
```

### **Problem: No camera access**
- Check browser camera permissions
- Use different browser
- Restart browser

### **Problem: Model file not found**
- Verify file path in console error
- Copy `cnn8grps_rad1_model.h5` to correct location
- Check file isn't corrupted

### **Problem: Predictions not accurate**
- Ensure good lighting
- Keep hands within frame
- Clear hand gestures (fingers visible)

## 📚 Next Steps

1. **Read Full Documentation:** See `README.md`
2. **Understand Architecture:** Check comments in `app.py`
3. **Customize:** Edit `sign_to_text.js` to change prediction frequency
4. **Deploy:** Set `debug=False` for production

## 📞 Support

For detailed setup and troubleshooting, refer to `README.md`

Enjoy SignWave! 🎉
