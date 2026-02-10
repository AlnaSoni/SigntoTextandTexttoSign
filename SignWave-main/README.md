# SignWave - Flask Application Setup

## Overview
SignWave is a comprehensive sign language translation platform with two main features:
1. **Sign to Text** - Convert sign language gestures to text using AI
2. **Text to Sign** - Convert text to sign language animations

This guide covers the SignWave Flask application structure and how to run it.

## Project Structure

```
SignWave-main/
├── app.py                          # Main Flask application
├── sign_to_text_handler.py         # Sign to Text ML logic
├── requirements.txt                # Python dependencies
├── templates/
│   ├── index.html                  # Landing page
│   └── sign_to_text.html          # Sign to Text interface
├── static/
│   ├── css/
│   │   ├── index.css              # Landing page styles
│   │   └── sign_to_text.css       # Sign to Text styles
│   └── js/
│       └── sign_to_text.js        # Sign to Text client-side logic
└── index.html                      # Original landing page (backup)
```

## Installation

### Prerequisites
- Python 3.8 or higher
- Pip package manager
- Webcam (for Sign to Text feature)

### Setup Steps

1. **Navigate to SignWave folder:**
   ```bash
   cd Sign-Language-To-Text-and-Speech-Conversion-main/..
   cd SignWave-main
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   
   # Activate virtual environment
   # On Windows:
   venv\Scripts\activate
   
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Ensure model file exists:**
   - Place `cnn8grps_rad1_model.h5` in the `Sign-Language-To-Text-and-Speech-Conversion-main` folder

## Running the Application

### Start the Flask Server:
```bash
python app.py
```

The application will start on `http://127.0.0.1:5000`

### Access the Application:
- **Landing Page:** http://127.0.0.1:5000/
- **Sign to Text:** http://127.0.0.1:5000/sign-to-text
- **Text to Sign:** http://127.0.0.1:5001 (runs on separate Flask server)

## Features

### Landing Page (/)
- Introduction to SignWave
- Navigation to Sign to Text and Text to Sign features
- About section
- Contact form
- FAQ section

### Sign to Text (/sign-to-text)
- Real-time webcam capture
- Hand detection and skeleton visualization
- Character prediction
- Spelling suggestions using enchant dictionary
- Text accumulation and editing
- Clear text functionality

### Text to Sign (/text-to-sign)
- Redirects to the Text-to-ASLP2 Flask application
- Runs on port 5001

## API Endpoints

### POST /api/predict
Sends a webcam frame for sign prediction.

**Request:**
```json
{
  "frame": "data:image/jpeg;base64,..."
}
```

**Response:**
```json
{
  "success": true,
  "character": "A",
  "text": "HELLO",
  "suggestions": ["hello", "hell", "hallo"]
}
```

### POST /api/predict (Clear)
Clears accumulated text.

**Request:**
```json
{
  "action": "clear"
}
```

### GET /api/state
Retrieves current handler state.

**Response:**
```json
{
  "success": true,
  "state": {
    "text": "HELLO",
    "character": "A"
  }
}
```

## Configuration

### Model Path
The app looks for the model file at:
```
../Sign-Language-To-Text-and-Speech-Conversion-main/cnn8grps_rad1_model.h5
```

If the model is in a different location, update the path in `app.py`:
```python
model_path = '/path/to/cnn8grps_rad1_model.h5'
```

### Port Configuration
- Flask main app runs on port 5000
- Text to Sign app should run on port 5001

To change ports, modify `app.py`:
```python
app.run(debug=True, port=YOUR_PORT)
```

## Troubleshooting

### Model Not Found
- Ensure `cnn8grps_rad1_model.h5` exists in the Sign-Language-To-Text folder
- Check the file path in `app.py`

### Camera Not Accessible
- Grant browser permissions to access camera
- Ensure no other app is using the camera
- Try allowing camera access in browser settings

### Pyenchant Issues (Windows)
If pyenchant fails to import:
1. Download Hunspell binaries from: http://hunspell.github.io/
2. Add to system PATH or install enchant:
   ```bash
   # Windows: Download from http://www.gnu.org/software/aspell/
   # Or use: pip install pyenchant
   ```

### Dependencies Issues
If you encounter dependency conflicts:
```bash
pip install -r requirements.txt --upgrade --force
```

## Performance Tips

1. **Reduce frame capture rate:** Modify interval in `sign_to_text.js`:
   ```javascript
   predictionIntervalId = setInterval(captureAndPredict, 1000); // 1 second
   ```

2. **Disable suggestions:** Comment out suggestion updates for faster processing

3. **Use GPU acceleration:** Ensure TensorFlow is configured for GPU if available

## Development

### Adding New Routes
Add new routes in `app.py`:
```python
@app.route('/new-route')
def new_route():
    return render_template('new_template.html')
```

### Modifying Prediction Logic
Edit `sign_to_text_handler.py` to adjust:
- Hand detection parameters
- Character classification rules
- Suggestion logic

### Styling
- Landing page: `static/css/index.css`
- Sign to Text page: `static/css/sign_to_text.css`

## Security Notes

⚠️ **Important:**
- This is a development-ready application
- The `debug=True` setting should be disabled in production
- Never expose API keys or credentials in code
- Validate all user inputs properly
- Use HTTPS in production

## License

[Add your license information here]

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review application logs in console
3. Check browser developer tools (F12) for client-side errors

## Future Enhancements

- [ ] Add authentication system
- [ ] Database integration for storing predictions
- [ ] Multi-language support
- [ ] Mobile app version
- [ ] Real-time collaborative translation
- [ ] Advanced hand gesture recognition
- [ ] Integration with more sign languages
