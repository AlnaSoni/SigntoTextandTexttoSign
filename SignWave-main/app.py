from flask import Flask, render_template, request, jsonify, redirect, url_for, send_from_directory
import os
import sys
import subprocess

app = Flask(__name__)

# Add paths for imports
SIGNWAVE_DIR = os.path.dirname(os.path.abspath(__file__))
SIGN_TO_TEXT_DIR = os.path.join(os.path.dirname(SIGNWAVE_DIR), 'Sign-Language-To-Text-and-Speech-Conversion-main')
TTS_DIR = os.path.join(os.path.dirname(SIGNWAVE_DIR), 'tts', 'Text-to-ASLP2-main', 'python_web')

if SIGN_TO_TEXT_DIR not in sys.path:
    sys.path.insert(0, SIGN_TO_TEXT_DIR)

# Global handler instance (shared across requests)
sign_to_text_handler = None

def get_handler():
    """Get or create the sign to text handler"""
    global sign_to_text_handler
    if sign_to_text_handler is None:
        try:
            from sign_to_text_handler import SignToTextHandler
            model_path = os.path.join(SIGN_TO_TEXT_DIR, 'cnn8grps_rad1_model.h5')
            sign_to_text_handler = SignToTextHandler(model_path=model_path)
        except Exception as e:
            print(f"Warning: Could not initialize handler: {e}")
            from sign_to_text_handler import SignToTextHandler
            sign_to_text_handler = SignToTextHandler()
    return sign_to_text_handler


@app.route('/')
def index():
    """Landing page"""
    return render_template('index.html')


@app.route('/<filename>')
def serve_root_files(filename):
    """Serve image files from static directory or root"""
    # Try static folder first
    static_path = os.path.join(os.path.dirname(__file__), 'static', filename)
    if os.path.exists(static_path):
        return send_from_directory(os.path.join(os.path.dirname(__file__), 'static'), filename)
    # Then try root directory
    root_path = os.path.join(os.path.dirname(__file__), filename)
    if os.path.exists(root_path):
        return send_from_directory(os.path.dirname(__file__), filename)
    return "File not found", 404


@app.route('/sign-to-text')
def sign_to_text():
    """Launch the Sign to Text application (final_pred.py)"""
    try:
        # Launch final_pred.py in the Sign-Language-To-Text-and-Speech-Conversion-main directory
        final_pred_path = os.path.join(SIGN_TO_TEXT_DIR, 'final_pred.py')
        if os.path.exists(final_pred_path):
            print(f"Launching: {final_pred_path}")
            print(f"Working directory: {SIGN_TO_TEXT_DIR}")
            
            # On Windows, create a new console window with proper environment
            if sys.platform == 'win32':
                # Get the current Python executable
                python_exe = sys.executable
                print(f"Using Python: {python_exe}")
                
                # Create new process with new console window, fully visible
                process = subprocess.Popen(
                    [python_exe, 'final_pred.py'],
                    cwd=SIGN_TO_TEXT_DIR,
                    creationflags=subprocess.CREATE_NEW_CONSOLE,
                    env=os.environ.copy()
                )
                print(f"Process created with PID: {process.pid}")
            else:
                # On Unix/Linux
                process = subprocess.Popen(
                    [sys.executable, final_pred_path],
                    cwd=SIGN_TO_TEXT_DIR,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )
                print(f"Process created with PID: {process.pid}")
            
            return jsonify({'success': True, 'message': 'Sign to Text application launched', 'pid': process.pid}), 200
        else:
            print(f"File not found: {final_pred_path}")
            return jsonify({'success': False, 'message': f'final_pred.py not found at {final_pred_path}'}), 404
    except Exception as e:
        print(f"Error launching final_pred.py: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500


@app.route('/text-to-sign')
def text_to_sign():
    """Redirect to Text to Sign app"""
    return redirect('http://127.0.0.1:5001')


@app.route('/api/predict', methods=['POST'])
def predict():
    """API endpoint for sign prediction"""
    try:
        data = request.get_json()
        action = data.get('action')
        
        handler = get_handler()
        
        # Handle clear action
        if action == 'clear':
            handler.clear_text()
            return jsonify({
                'success': True,
                'message': 'Text cleared',
                'text': '',
                'suggestions': []
            })
        
        # Handle prediction
        frame_data = data.get('frame')
        if not frame_data:
            return jsonify({
                'success': False,
                'error': 'No frame data provided'
            }), 400
        
        prediction = handler.predict_from_frame(frame_data)
        
        return jsonify({
            'success': prediction.get('success', False),
            'character': prediction.get('character', ''),
            'text': prediction.get('text', ''),
            'suggestions': prediction.get('suggestions', []),
            'skeleton': prediction.get('skeleton', ''),
            'message': prediction.get('message', '')
        })
    except Exception as e:
        print(f"Prediction error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/state', methods=['GET'])
def get_state():
    """Get current handler state"""
    try:
        handler = get_handler()
        state = handler.get_state()
        return jsonify({
            'success': True,
            'state': state
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


if __name__ == '__main__':
    # Create templates and static folders if they don't exist
    os.makedirs(os.path.join(os.path.dirname(__file__), 'templates'), exist_ok=True)
    os.makedirs(os.path.join(os.path.dirname(__file__), 'static', 'css'), exist_ok=True)
    os.makedirs(os.path.join(os.path.dirname(__file__), 'static', 'js'), exist_ok=True)
    
    print("\n" + "="*60)
    print("SignWave Flask Application Started")
    print("="*60)
    print("\nAccess the application at:")
    print("  Landing Page:  http://127.0.0.1:5000/")
    print("  Sign to Text:  http://127.0.0.1:5000/sign-to-text")
    print("  Text to Sign:  http://127.0.0.1:5001 (separate app)")
    print("\nNote: Make sure the model file is in the correct location")
    print("="*60 + "\n")
    
    app.run(debug=True, port=5000, use_reloader=False)
