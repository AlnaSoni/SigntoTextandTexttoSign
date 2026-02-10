// Sign to Text JavaScript
let video = null;
let canvas = null;
let ctx = null;
let cameraActive = false;
let predictionIntervalId = null;

document.addEventListener('DOMContentLoaded', function() {
    video = document.getElementById('webcam');
    canvas = document.getElementById('canvas');
    ctx = canvas.getContext('2d');
    
    const startBtn = document.getElementById('startBtn');
    const stopBtn = document.getElementById('stopBtn');
    const clearBtn = document.getElementById('clearBtn');
    
    startBtn.addEventListener('click', startCamera);
    stopBtn.addEventListener('click', stopCamera);
    clearBtn.addEventListener('click', clearText);
});

async function startCamera() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ 
            video: { width: 640, height: 480, facingMode: 'user' } 
        });
        video.srcObject = stream;
        
        // Wait for video to load and then play
        video.onloadedmetadata = function() {
            console.log('Video loaded. Dimensions:', video.videoWidth, 'x', video.videoHeight);
            video.play().catch(err => console.error('Play error:', err));
        };
        
        document.getElementById('startBtn').disabled = true;
        document.getElementById('stopBtn').disabled = false;
        
        cameraActive = true;
        
        // Start prediction interval after brief delay
        setTimeout(() => {
            predictionIntervalId = setInterval(captureAndPredict, 500); // Every 500ms
        }, 500);
        
    } catch (error) {
        console.error('Error accessing camera:', error);
        alert('Could not access camera. Please check permissions.');
    }
}

function stopCamera() {
    if (video.srcObject) {
        const tracks = video.srcObject.getTracks();
        tracks.forEach(track => track.stop());
    }
    
    document.getElementById('startBtn').disabled = false;
    document.getElementById('stopBtn').disabled = true;
    
    cameraActive = false;
    
    if (predictionIntervalId) {
        clearInterval(predictionIntervalId);
    }
    
    // Clear canvas
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    document.getElementById('currentChar').textContent = '-';
}

async function captureAndPredict() {
    if (!cameraActive || !video) return;
    
    try {
        // Wait for video to load dimensions
        if (video.videoWidth === 0 || video.videoHeight === 0) {
            console.log('Waiting for video to load...');
            return;
        }
        
        // Create temporary canvas for capturing frame
        const tempCanvas = document.createElement('canvas');
        tempCanvas.width = video.videoWidth;
        tempCanvas.height = video.videoHeight;
        const tempCtx = tempCanvas.getContext('2d');
        
        // Flip horizontally for mirror effect
        tempCtx.scale(-1, 1);
        tempCtx.drawImage(video, -tempCanvas.width, 0);
        
        // Convert to base64
        const frameData = tempCanvas.toDataURL('image/jpeg', 0.8);
        
        // Send to server
        const response = await fetch('/api/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ frame: frameData })
        });
        
        const result = await response.json();
        
        if (result.success) {
            // Update character display
            document.getElementById('currentChar').textContent = result.character || '-';
            
            // Update text area
            document.getElementById('predictedText').value = result.text;
            
            // Update suggestions
            updateSuggestions(result.suggestions);
            
            // Draw hand skeleton if server sent it
            if (result.skeleton) {
                const skeletonImg = new Image();
                skeletonImg.onload = function() {
                    ctx.clearRect(0, 0, canvas.width, canvas.height);
                    ctx.drawImage(skeletonImg, 0, 0);
                };
                skeletonImg.src = 'data:image/png;base64,' + result.skeleton;
            }
        } else {
            console.log('Prediction error:', result.message);
            document.getElementById('currentChar').textContent = '-';
        }
        
    } catch (error) {
        console.error('Error in prediction:', error);
    }
}

function updateSuggestions(suggestions) {
    const suggestionsList = document.getElementById('suggestionsList');
    
    if (!suggestions || suggestions.length === 0) {
        suggestionsList.innerHTML = '<p>No suggestions available</p>';
        return;
    }
    
    let html = '';
    suggestions.forEach(suggestion => {
        html += `<div class="suggestion-item" onclick="insertSuggestion('${suggestion}')">${suggestion}</div>`;
    });
    
    suggestionsList.innerHTML = html;
}

function insertSuggestion(word) {
    const textArea = document.getElementById('predictedText');
    const text = textArea.value;
    
    // Find last word boundary
    const lastSpaceIdx = text.lastIndexOf(' ');
    const beforeLastWord = lastSpaceIdx === -1 ? '' : text.substring(0, lastSpaceIdx + 1);
    
    textArea.value = beforeLastWord + word;
}

function clearText() {
    document.getElementById('predictedText').value = '';
    document.getElementById('suggestionsList').innerHTML = '<p>Suggestions will appear as you type...</p>';
    
    // Call backend to clear text
    fetch('/api/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ action: 'clear' })
    }).catch(e => console.log('Clear action sent'));
}

// Auto-scroll text area to bottom
document.addEventListener('DOMContentLoaded', function() {
    const textArea = document.getElementById('predictedText');
    textArea.addEventListener('input', function() {
        this.scrollTop = this.scrollHeight;
    });
});
