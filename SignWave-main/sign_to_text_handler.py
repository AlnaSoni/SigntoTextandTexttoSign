"""
Sign to Text Handler - Extracts prediction logic from final_pred.py
"""
import base64
import cv2
import numpy as np
import math
import enchant
import os
from io import BytesIO
from PIL import Image

# Dynamic mediapipe import with fallback
try:
    from cvzone.HandTrackingModule import HandDetector
except ImportError:
    print("Warning: cvzone.HandDetector not available, will skip hand detection")
    HandDetector = None

class SignToTextHandler:
    def __init__(self, model_path=None):
        """Initialize the sign to text handler"""
        # If no model path provided, try common locations
        if model_path is None:
            possible_paths = [
                'cnn8grps_rad1_model.h5',
                os.path.join('..', 'Sign-Language-To-Text-and-Speech-Conversion-main', 'cnn8grps_rad1_model.h5'),
                os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'Sign-Language-To-Text-and-Speech-Conversion-main', 'cnn8grps_rad1_model.h5'))
            ]
            model_path = None
            for path in possible_paths:
                if os.path.exists(path):
                    model_path = path
                    break
        
        try:
            from tensorflow import keras
            if model_path and os.path.exists(model_path):
                self.model = keras.models.load_model(model_path)
                print(f"✓ Model loaded from: {model_path}")
            else:
                self.model = None
                print(f"⚠ Model not found. Tried locations: {possible_paths}")
        except Exception as e:
            self.model = None
            print(f"Warning: Model not loaded. Error: {e}")
        
        if HandDetector:
            self.hd = HandDetector(maxHands=1)
            self.hd2 = HandDetector(maxHands=1)
        else:
            self.hd = None
            self.hd2 = None
        
        self.dict = enchant.Dict("en-US")
        self.offset = 29
        self.pts = None
        self.current_symbol = ""
        self.text = ""
        
        # Character tracking for special commands
        self.prev_char = ""
        self.count = -1
        self.ten_prev_char = [" " for _ in range(10)]
        
    def distance(self, x, y):
        """Calculate distance between two points"""
        return math.sqrt(((x[0] - y[0]) ** 2) + ((x[1] - y[1]) ** 2))
    
    def predict_from_frame(self, frame_data):
        """
        Predict from base64 encoded frame
        Args:
            frame_data: base64 encoded image string
        Returns:
            dict with prediction results
        """
        try:
            # Check if hand detector is available
            if self.hd is None or self.hd2 is None:
                return {
                    'success': False,
                    'character': '',
                    'text': self.text,
                    'suggestions': [],
                    'message': 'Hand detection not available - cvzone/mediapipe issue'
                }
            
            # Decode base64 image
            if isinstance(frame_data, str):
                frame_data = frame_data.split(',')[1] if ',' in frame_data else frame_data
            
            image_bytes = base64.b64decode(frame_data)
            image = Image.open(BytesIO(image_bytes))
            cv2image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            
            # Find hands in frame
            hands = self.hd.findHands(cv2image, draw=False, flipType=True)
            
            if not hands or not hands[0]:
                return {
                    'success': False,
                    'character': '',
                    'text': self.text,
                    'suggestions': [],
                    'message': 'No hands detected'
                }
            
            # Extract hand and create hand skeleton image
            hand = hands[0]
            bbox = hand[0]['bbox']
            x, y, w, h = bbox
            
            # Extract hand region
            hand_image = cv2image[max(0, y - self.offset):y + h + self.offset, 
                                   max(0, x - self.offset):x + w + self.offset]
            
            if hand_image.size == 0:
                return {
                    'success': False,
                    'character': '',
                    'text': self.text,
                    'suggestions': [],
                    'message': 'Invalid hand region'
                }
            
            # Create white background for hand skeleton
            white = np.ones((400, 400, 3), dtype=np.uint8) * 255
            
            # Find hand landmarks in extracted region
            handz = self.hd2.findHands(hand_image, draw=False, flipType=True)
            
            if not handz or not handz[0]:
                return {
                    'success': False,
                    'character': '',
                    'text': self.text,
                    'suggestions': [],
                    'message': 'Hand landmarks not detected'
                }
            
            hand_data = handz[0]
            self.pts = hand_data[0]['lmList']
            
            # Draw hand skeleton
            white = self._draw_hand_skeleton(white)
            
            # Convert skeleton to base64
            skeleton_img = Image.fromarray(white)
            skeleton_buffer = BytesIO()
            skeleton_img.save(skeleton_buffer, format='PNG')
            skeleton_b64 = base64.b64encode(skeleton_buffer.getvalue()).decode('utf-8')
            
            # Predict character
            character = self._predict_character(white)
            
            # Handle special character logic from final_pred.py
            self.current_symbol = character
            
            # Handle "next" command (replaces partial word with suggestion)
            if character == "next" and self.prev_char != "next":
                if self.ten_prev_char[(self.count - 2) % 10] != "next":
                    if self.ten_prev_char[(self.count - 2) % 10] == "Backspace":
                        self.text = self.text[0:-1]
                    else:
                        if self.ten_prev_char[(self.count - 2) % 10] != "Backspace":
                            self.text = self.text + self.ten_prev_char[(self.count - 2) % 10]
                else:
                    if self.ten_prev_char[(self.count - 0) % 10] != "Backspace":
                        self.text = self.text + self.ten_prev_char[(self.count - 0) % 10]
            
            # Handle space
            if character == " " and self.prev_char != " ":
                self.text = self.text + " "
            
            # Handle regular characters and backspace
            if character and character not in [" ", "Backspace", "next"]:
                self.text += character
            elif character == "Backspace":
                self.text = self.text[:-1]
            
            # Update character tracking
            self.prev_char = character
            self.count += 1
            self.ten_prev_char[self.count % 10] = character
            
            # Get suggestions
            suggestions = self._get_suggestions(self.text)
            
            return {
                'success': True,
                'character': character,
                'text': self.text,
                'suggestions': suggestions,
                'skeleton': skeleton_b64,
                'message': 'Prediction successful'
            }
            
        except Exception as e:
            print(f"Error in predict_from_frame: {e}")
            return {
                'success': False,
                'character': '',
                'text': self.text,
                'suggestions': [],
                'message': str(e)
            }
    
    def _draw_hand_skeleton(self, canvas):
        """Draw hand skeleton on canvas"""
        try:
            if self.pts is None or len(self.pts) < 21:
                return canvas
            
            # Use actual hand dimensions from points
            xs = [pt[0] for pt in self.pts]
            ys = [pt[1] for pt in self.pts]
            min_x, max_x = min(xs), max(xs)
            min_y, max_y = min(ys), max(ys)
            w = int(max_x - min_x)
            h = int(max_y - min_y)
            w = max(w, 50)  # Minimum size
            h = max(h, 50)
            
            os = ((400 - w) // 2) - 15
            os1 = ((400 - h) // 2) - 15
            
            # Draw finger connections
            finger_connections = [
                [0, 1, 2, 3, 4],  # thumb
                [0, 5, 6, 7, 8],  # index
                [0, 9, 10, 11, 12],  # middle
                [0, 13, 14, 15, 16],  # ring
                [0, 17, 18, 19, 20]  # pinky
            ]
            
            for connection in finger_connections:
                for i in range(len(connection) - 1):
                    pt1 = self.pts[connection[i]]
                    pt2 = self.pts[connection[i + 1]]
                    cv2.line(canvas, 
                            (int(pt1[0] + os), int(pt1[1] + os1)),
                            (int(pt2[0] + os), int(pt2[1] + os1)),
                            (0, 255, 0), 3)
            
            # Draw hand center lines
            cv2.line(canvas, 
                    (int(self.pts[5][0] + os), int(self.pts[5][1] + os1)),
                    (int(self.pts[9][0] + os), int(self.pts[9][1] + os1)),
                    (0, 255, 0), 3)
            cv2.line(canvas,
                    (int(self.pts[9][0] + os), int(self.pts[9][1] + os1)),
                    (int(self.pts[13][0] + os), int(self.pts[13][1] + os1)),
                    (0, 255, 0), 3)
            cv2.line(canvas,
                    (int(self.pts[13][0] + os), int(self.pts[13][1] + os1)),
                    (int(self.pts[17][0] + os), int(self.pts[17][1] + os1)),
                    (0, 255, 0), 3)
            cv2.line(canvas,
                    (int(self.pts[0][0] + os), int(self.pts[0][1] + os1)),
                    (int(self.pts[5][0] + os), int(self.pts[5][1] + os1)),
                    (0, 255, 0), 3)
            cv2.line(canvas,
                    (int(self.pts[0][0] + os), int(self.pts[0][1] + os1)),
                    (int(self.pts[17][0] + os), int(self.pts[17][1] + os1)),
                    (0, 255, 0), 3)
            
            # Draw hand joints
            for i in range(21):
                cv2.circle(canvas, 
                          (int(self.pts[i][0] + os), int(self.pts[i][1] + os1)),
                          2, (0, 0, 255), 1)
            
            return canvas
        except Exception as e:
            print(f"Error drawing skeleton: {e}")
            return canvas
    
    def _predict_character(self, test_image):
        """Predict character from hand skeleton image"""
        if self.model is None:
            return ''
        
        try:
            # Preprocess image
            test_image = test_image.reshape(1, 400, 400, 3)
            prob = np.array(self.model.predict(test_image)[0], dtype='float32')
            
            ch1 = np.argmax(prob)  # Returns integer index
            prob[ch1] = 0
            ch2 = np.argmax(prob)  # Returns integer index
            
            # Apply classification rules
            ch1 = self._apply_classification_rules(int(ch1), int(ch2))
            
            return ch1
        except Exception as e:
            print(f"Error in prediction: {e}")
            return ''
    
    def _apply_classification_rules(self, ch1, ch2):
        """Apply hand pose classification rules from final_pred.py"""
        try:
            if self.pts is None or len(self.pts) < 21:
                return ''
            
            pl = [ch1, ch2]
            
            # condition for [Aemnst]
            l = [[5, 2], [5, 3], [3, 5], [3, 6], [3, 0], [3, 2], [6, 4], [6, 1], [6, 2], [6, 6], [6, 7], [6, 0], [6, 5],
                 [4, 1], [1, 0], [1, 1], [6, 3], [1, 6], [5, 6], [5, 1], [4, 5], [1, 4], [1, 5], [2, 0], [2, 6], [4, 6],
                 [1, 0], [5, 7], [1, 6], [6, 1], [7, 6], [2, 5], [7, 1], [5, 4], [7, 0], [7, 5], [7, 2]]
            if pl in l:
                if (self.pts[6][1] < self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and self.pts[18][1] < self.pts[20][1]):
                    ch1 = 0

            # condition for [o][s]
            l = [[2, 2], [2, 1]]
            if pl in l:
                if (self.pts[5][0] < self.pts[4][0]):
                    ch1 = 0

            # condition for [c0][aemnst]
            l = [[0, 0], [0, 6], [0, 2], [0, 5], [0, 1], [0, 7], [5, 2], [7, 6], [7, 1]]
            pl = [ch1, ch2]
            if pl in l:
                if (self.pts[0][0] > self.pts[8][0] and self.pts[0][0] > self.pts[4][0] and self.pts[0][0] > self.pts[12][0] and self.pts[0][0] > self.pts[16][0] and self.pts[0][0] > self.pts[20][0]) and self.pts[5][0] > self.pts[4][0]:
                    ch1 = 2

            # condition for [c0][aemnst]
            l = [[6, 0], [6, 6], [6, 2]]
            pl = [ch1, ch2]
            if pl in l:
                if self.distance(self.pts[8], self.pts[16]) < 52:
                    ch1 = 2

            # condition for [gh][bdfikruvw]
            l = [[1, 4], [1, 5], [1, 6], [1, 3], [1, 0]]
            pl = [ch1, ch2]
            if pl in l:
                if self.pts[6][1] > self.pts[8][1] and self.pts[14][1] < self.pts[16][1] and self.pts[18][1] < self.pts[20][1] and self.pts[0][0] < self.pts[8][0] and self.pts[0][0] < self.pts[12][0] and self.pts[0][0] < self.pts[16][0] and self.pts[0][0] < self.pts[20][0]:
                    ch1 = 3

            # con for [gh][l]
            l = [[4, 6], [4, 1], [4, 5], [4, 3], [4, 7]]
            pl = [ch1, ch2]
            if pl in l:
                if self.pts[4][0] > self.pts[0][0]:
                    ch1 = 3

            # con for [gh][pqz]
            l = [[5, 3], [5, 0], [5, 7], [5, 4], [5, 2], [5, 1], [5, 5]]
            pl = [ch1, ch2]
            if pl in l:
                if self.pts[2][1] + 15 < self.pts[16][1]:
                    ch1 = 3

            # con for [l][x]
            l = [[6, 4], [6, 1], [6, 2]]
            pl = [ch1, ch2]
            if pl in l:
                if self.distance(self.pts[4], self.pts[11]) > 55:
                    ch1 = 4

            # con for [l][d]
            l = [[1, 4], [1, 6], [1, 1]]
            pl = [ch1, ch2]
            if pl in l:
                if (self.distance(self.pts[4], self.pts[11]) > 50) and (self.pts[6][1] > self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and self.pts[18][1] < self.pts[20][1]):
                    ch1 = 4

            # con for [l][gh]
            l = [[3, 6], [3, 4]]
            pl = [ch1, ch2]
            if pl in l:
                if (self.pts[4][0] < self.pts[0][0]):
                    ch1 = 4

            # con for [l][c0]
            l = [[2, 2], [2, 5], [2, 4]]
            pl = [ch1, ch2]
            if pl in l:
                if (self.pts[1][0] < self.pts[12][0]):
                    ch1 = 4

            # con for [gh][z]
            l = [[3, 6], [3, 5], [3, 4]]
            pl = [ch1, ch2]
            if pl in l:
                if (self.pts[6][1] > self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and self.pts[18][1] < self.pts[20][1]) and self.pts[4][1] > self.pts[10][1]:
                    ch1 = 5

            # con for [gh][pq]
            l = [[3, 2], [3, 1], [3, 6]]
            pl = [ch1, ch2]
            if pl in l:
                if self.pts[4][1] + 17 > self.pts[8][1] and self.pts[4][1] + 17 > self.pts[12][1] and self.pts[4][1] + 17 > self.pts[16][1] and self.pts[4][1] + 17 > self.pts[20][1]:
                    ch1 = 5

            # con for [l][pqz]
            l = [[4, 4], [4, 5], [4, 2], [7, 5], [7, 6], [7, 0]]
            pl = [ch1, ch2]
            if pl in l:
                if self.pts[4][0] > self.pts[0][0]:
                    ch1 = 5

            # con for [pqz][aemnst]
            l = [[0, 2], [0, 6], [0, 1], [0, 5], [0, 0], [0, 7], [0, 4], [0, 3], [2, 7]]
            pl = [ch1, ch2]
            if pl in l:
                if self.pts[0][0] < self.pts[8][0] and self.pts[0][0] < self.pts[12][0] and self.pts[0][0] < self.pts[16][0] and self.pts[0][0] < self.pts[20][0]:
                    ch1 = 5

            # con for [pqz][yj]
            l = [[5, 7], [5, 2], [5, 6]]
            pl = [ch1, ch2]
            if pl in l:
                if self.pts[3][0] < self.pts[0][0]:
                    ch1 = 7

            # con for [l][yj]
            l = [[4, 6], [4, 2], [4, 4], [4, 1], [4, 5], [4, 7]]
            pl = [ch1, ch2]
            if pl in l:
                if self.pts[6][1] < self.pts[8][1]:
                    ch1 = 7

            # con for [x][yj]
            l = [[6, 7], [0, 7], [0, 1], [0, 0], [6, 4], [6, 6], [6, 5], [6, 1]]
            pl = [ch1, ch2]
            if pl in l:
                if self.pts[18][1] > self.pts[20][1]:
                    ch1 = 7

            # condition for [x][aemnst]
            l = [[0, 4], [0, 2], [0, 3], [0, 1], [0, 6]]
            pl = [ch1, ch2]
            if pl in l:
                if self.pts[5][0] > self.pts[16][0]:
                    ch1 = 6

            # condition for [yj][x]
            l = [[7, 2]]
            pl = [ch1, ch2]
            if pl in l:
                if self.pts[18][1] < self.pts[20][1] and self.pts[8][1] < self.pts[10][1]:
                    ch1 = 6

            # condition for [c0][x]
            l = [[2, 1], [2, 2], [2, 6], [2, 7], [2, 0]]
            pl = [ch1, ch2]
            if pl in l:
                if self.distance(self.pts[8], self.pts[16]) > 50:
                    ch1 = 6

            # con for [l][x]
            l = [[4, 6], [4, 2], [4, 1], [4, 4]]
            pl = [ch1, ch2]
            if pl in l:
                if self.distance(self.pts[4], self.pts[11]) < 60:
                    ch1 = 6

            # con for [x][d]
            l = [[1, 4], [1, 6], [1, 0], [1, 2]]
            pl = [ch1, ch2]
            if pl in l:
                if self.pts[5][0] - self.pts[4][0] - 15 > 0:
                    ch1 = 6

            # con for [b][pqz]
            l = [[5, 0], [5, 1], [5, 4], [5, 5], [5, 6], [6, 1], [7, 6], [0, 2], [7, 1], [7, 4], [6, 6], [7, 2], [5, 0],
                 [6, 3], [6, 4], [7, 5], [7, 2]]
            pl = [ch1, ch2]
            if pl in l:
                if (self.pts[6][1] > self.pts[8][1] and self.pts[10][1] > self.pts[12][1] and self.pts[14][1] > self.pts[16][1] and self.pts[18][1] > self.pts[20][1]):
                    ch1 = 1

            # con for [f][pqz]
            l = [[6, 1], [6, 0], [0, 3], [6, 4], [2, 2], [0, 6], [6, 2], [7, 6], [4, 6], [4, 1], [4, 2], [0, 2], [7, 1],
                 [7, 4], [6, 6], [7, 2], [7, 5], [7, 2]]
            pl = [ch1, ch2]
            if pl in l:
                if (self.pts[6][1] < self.pts[8][1] and self.pts[10][1] > self.pts[12][1] and self.pts[14][1] > self.pts[16][1] and
                        self.pts[18][1] > self.pts[20][1]):
                    ch1 = 1

            l = [[6, 1], [6, 0], [4, 2], [4, 1], [4, 6], [4, 4]]
            pl = [ch1, ch2]
            if pl in l:
                if (self.pts[10][1] > self.pts[12][1] and self.pts[14][1] > self.pts[16][1] and
                        self.pts[18][1] > self.pts[20][1]):
                    ch1 = 1

            # con for [d][pqz]
            l = [[5, 0], [3, 4], [3, 0], [3, 1], [3, 5], [5, 5], [5, 4], [5, 1], [7, 6]]
            pl = [ch1, ch2]
            if pl in l:
                if ((self.pts[6][1] > self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and
                     self.pts[18][1] < self.pts[20][1]) and (self.pts[2][0] < self.pts[0][0]) and self.pts[4][1] > self.pts[14][1]):
                    ch1 = 1

            l = [[4, 1], [4, 2], [4, 4]]
            pl = [ch1, ch2]
            if pl in l:
                if (self.distance(self.pts[4], self.pts[11]) < 50) and (
                        self.pts[6][1] > self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and self.pts[18][1] <
                        self.pts[20][1]):
                    ch1 = 1

            l = [[3, 4], [3, 0], [3, 1], [3, 5], [3, 6]]
            pl = [ch1, ch2]
            if pl in l:
                if ((self.pts[6][1] > self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and
                     self.pts[18][1] < self.pts[20][1]) and (self.pts[2][0] < self.pts[0][0]) and self.pts[14][1] < self.pts[4][1]):
                    ch1 = 1

            l = [[6, 6], [6, 4], [6, 1], [6, 2]]
            pl = [ch1, ch2]
            if pl in l:
                if self.pts[5][0] - self.pts[4][0] - 15 < 0:
                    ch1 = 1

            # con for [i][pqz]
            l = [[5, 4], [5, 5], [5, 1], [0, 3], [0, 7], [5, 0], [0, 2], [6, 2], [7, 5], [7, 1], [7, 6], [7, 7]]
            pl = [ch1, ch2]
            if pl in l:
                if ((self.pts[6][1] < self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and
                     self.pts[18][1] > self.pts[20][1])):
                    ch1 = 1

            # con for [yj][bfdi]
            l = [[1, 5], [1, 7], [1, 1], [1, 6], [1, 3], [1, 0]]
            pl = [ch1, ch2]
            if pl in l:
                if (self.pts[4][0] < self.pts[5][0] + 15) and (
                (self.pts[6][1] < self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and
                 self.pts[18][1] > self.pts[20][1])):
                    ch1 = 7

            # con for [uvr]
            l = [[5, 5], [5, 0], [5, 4], [5, 1], [4, 6], [4, 1], [7, 6], [3, 0], [3, 5]]
            pl = [ch1, ch2]
            if pl in l:
                if ((self.pts[6][1] > self.pts[8][1] and self.pts[10][1] > self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and
                     self.pts[18][1] < self.pts[20][1])) and self.pts[4][1] > self.pts[14][1]:
                    ch1 = 1

            # con for [w]
            fg = 13
            l = [[3, 5], [3, 0], [3, 6], [5, 1], [4, 1], [2, 0], [5, 0], [5, 5]]
            pl = [ch1, ch2]
            if pl in l:
                if not (self.pts[0][0] + fg < self.pts[8][0] and self.pts[0][0] + fg < self.pts[12][0] and self.pts[0][0] + fg < self.pts[16][0] and
                        self.pts[0][0] + fg < self.pts[20][0]) and not (
                        self.pts[0][0] > self.pts[8][0] and self.pts[0][0] > self.pts[12][0] and self.pts[0][0] > self.pts[16][0] and self.pts[0][0] > self.pts[20][0]) and self.distance(self.pts[4], self.pts[11]) < 50:
                    ch1 = 1

            l = [[5, 0], [5, 5], [0, 1]]
            pl = [ch1, ch2]
            if pl in l:
                if self.pts[6][1] > self.pts[8][1] and self.pts[10][1] > self.pts[12][1] and self.pts[14][1] > self.pts[16][1]:
                    ch1 = 1

            # Now map group indices to specific letters
            if ch1 == 0:
                ch1 = 'S'
                if self.pts[4][0] < self.pts[6][0] and self.pts[4][0] < self.pts[10][0] and self.pts[4][0] < self.pts[14][0] and self.pts[4][0] < self.pts[18][0]:
                    ch1 = 'A'
                if self.pts[4][0] > self.pts[6][0] and self.pts[4][0] < self.pts[10][0] and self.pts[4][0] < self.pts[14][0] and self.pts[4][0] < self.pts[18][0] and self.pts[4][1] < self.pts[14][1] and self.pts[4][1] < self.pts[18][1]:
                    ch1 = 'T'
                if self.pts[4][1] > self.pts[8][1] and self.pts[4][1] > self.pts[12][1] and self.pts[4][1] > self.pts[16][1] and self.pts[4][1] > self.pts[20][1]:
                    ch1 = 'E'
                if self.pts[4][0] > self.pts[6][0] and self.pts[4][0] > self.pts[10][0] and self.pts[4][0] > self.pts[14][0] and self.pts[4][1] < self.pts[18][1]:
                    ch1 = 'M'
                if self.pts[4][0] > self.pts[6][0] and self.pts[4][0] > self.pts[10][0] and self.pts[4][1] < self.pts[18][1] and self.pts[4][1] < self.pts[14][1]:
                    ch1 = 'N'

            if ch1 == 2:
                if self.distance(self.pts[12], self.pts[4]) > 42:
                    ch1 = 'C'
                else:
                    ch1 = 'O'

            if ch1 == 3:
                if (self.distance(self.pts[8], self.pts[12])) > 72:
                    ch1 = 'G'
                else:
                    ch1 = 'H'

            if ch1 == 7:
                if self.distance(self.pts[8], self.pts[4]) > 42:
                    ch1 = 'Y'
                else:
                    ch1 = 'J'

            if ch1 == 4:
                ch1 = 'L'

            if ch1 == 6:
                ch1 = 'X'

            if ch1 == 5:
                if self.pts[4][0] > self.pts[12][0] and self.pts[4][0] > self.pts[16][0] and self.pts[4][0] > self.pts[20][0]:
                    if self.pts[8][1] < self.pts[5][1]:
                        ch1 = 'Z'
                    else:
                        ch1 = 'Q'
                else:
                    ch1 = 'P'

            if ch1 == 1:
                if (self.pts[6][1] > self.pts[8][1] and self.pts[10][1] > self.pts[12][1] and self.pts[14][1] > self.pts[16][1] and self.pts[18][1] > self.pts[20][1]):
                    ch1 = 'B'
                if (self.pts[6][1] > self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and self.pts[18][1] < self.pts[20][1]):
                    ch1 = 'D'
                if (self.pts[6][1] < self.pts[8][1] and self.pts[10][1] > self.pts[12][1] and self.pts[14][1] > self.pts[16][1] and self.pts[18][1] > self.pts[20][1]):
                    ch1 = 'F'
                if (self.pts[6][1] < self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and self.pts[18][1] > self.pts[20][1]):
                    ch1 = 'I'
                if (self.pts[6][1] > self.pts[8][1] and self.pts[10][1] > self.pts[12][1] and self.pts[14][1] > self.pts[16][1] and self.pts[18][1] < self.pts[20][1]):
                    ch1 = 'W'
                if (self.pts[6][1] > self.pts[8][1] and self.pts[10][1] > self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and self.pts[18][1] < self.pts[20][1]) and self.pts[4][1] < self.pts[9][1]:
                    ch1 = 'K'
                if ((self.distance(self.pts[8], self.pts[12]) - self.distance(self.pts[6], self.pts[10])) < 8) and (
                        self.pts[6][1] > self.pts[8][1] and self.pts[10][1] > self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and self.pts[18][1] < self.pts[20][1]):
                    ch1 = 'U'
                if ((self.distance(self.pts[8], self.pts[12]) - self.distance(self.pts[6], self.pts[10])) >= 8) and (
                        self.pts[6][1] > self.pts[8][1] and self.pts[10][1] > self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and self.pts[18][1] < self.pts[20][1]) and (self.pts[4][1] > self.pts[9][1]):
                    ch1 = 'V'
                if (self.pts[8][0] > self.pts[12][0]) and (
                        self.pts[6][1] > self.pts[8][1] and self.pts[10][1] > self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and self.pts[18][1] < self.pts[20][1]):
                    ch1 = 'R'

            # Special cases for space, backspace, next
            if ch1 == 1 or ch1 =='E' or ch1 =='S' or ch1 =='X' or ch1 =='Y' or ch1 =='B':
                if (self.pts[6][1] > self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and self.pts[14][1] < self.pts[16][1] and self.pts[18][1] > self.pts[20][1]):
                    ch1=" "

            if ch1 == 'E' or ch1=='Y' or ch1=='B':
                if (self.pts[4][0] < self.pts[5][0]) and (self.pts[6][1] > self.pts[8][1] and self.pts[10][1] > self.pts[12][1] and self.pts[14][1] > self.pts[16][1] and self.pts[18][1] > self.pts[20][1]):
                    ch1="next"

            if (self.pts[0][0] > self.pts[8][0] and self.pts[0][0] > self.pts[12][0] and self.pts[0][0] > self.pts[16][0] and self.pts[0][0] > self.pts[20][0]) and (self.pts[4][1] < self.pts[8][1] and self.pts[4][1] < self.pts[12][1] and self.pts[4][1] < self.pts[16][1] and self.pts[4][1] < self.pts[20][1]) and (self.pts[4][1] < self.pts[6][1] and self.pts[4][1] < self.pts[10][1] and self.pts[4][1] < self.pts[14][1] and self.pts[4][1] < self.pts[18][1]):
                ch1 = 'Backspace'

            return ch1
        except Exception as e:
            print(f"Error in classification rules: {e}")
            return ''
    
    def _get_suggestions(self, partial_word):
        """Get spelling suggestions for current word"""
        try:
            if not partial_word or len(partial_word.strip()) == 0:
                return []
            
            # Extract last word
            st = partial_word.rfind(" ")
            word = partial_word[st + 1:].strip()
            
            if len(word) < 2:
                return []
            
            # Get spell check suggestions
            suggestions = self.dict.suggest(word)
            return suggestions[:4]  # Return top 4 suggestions
            
        except Exception as e:
            print(f"Error getting suggestions: {e}")
            return []
    
    def clear_text(self):
        """Clear the accumulated text and reset state"""
        self.text = ""
        self.current_symbol = ""
        self.prev_char = ""
        self.count = -1
        self.ten_prev_char = [" " for _ in range(10)]
    
    def get_state(self):
        """Get current state"""
        return {
            'text': self.text,
            'character': self.current_symbol
        }
