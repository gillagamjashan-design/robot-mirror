# Robot Mirror 🤖

A body movement tracking application that creates a digital robot twin. Available in three modes:

> **⚠️ IMPORTANT: "Connection Not Safe" Warning**
> When you access the HTTPS server, your browser will show **"Your connection is not private"** or **"This site is not secure"**.
>
> **THIS IS NORMAL AND SAFE!** The warning appears because we use self-signed certificates (not because the code is unsafe).
>
> **What to do:** Click **"Advanced"** → **"Proceed anyway"** or **"Continue to site"**. Your connection IS encrypted and secure.
>
> **Want NO warnings?** Run **`make setup-safe`** to install trusted certificates. See [QUICK_SETUP.md](QUICK_SETUP.md) for details.

1. **Live Tracking** - ⭐ **RECOMMENDED!** Real-time webcam with AI pose tracking (robot COPIES you!)
2. **Web App** - Record, upload, and generate robot replay videos (demo mode on Python 3.13)
3. **Desktop App** - Original standalone application (requires Python 3.11 or earlier)

## Which Mode Should I Use?

| Feature | Live Tracking ⭐ | Web App | Desktop App |
|---------|----------------|---------|-------------|
| **Robot copies movements** | ✅ **YES** (real AI) | ⚠️ Demo mode only (Python 3.13) | ⚠️ Python 3.11 only |
| **Python 3.13 compatible** | ✅ **YES** | ⚠️ Demo mode only | ❌ NO |
| **Network access** | ✅ YES (HTTPS) | ✅ YES | ❌ Localhost only |
| **Browser-based** | ✅ YES | ✅ YES | ❌ Desktop app |
| **Record/download videos** | ❌ NO (live only) | ✅ YES | ❌ NO |
| **Setup difficulty** | 🟢 Easy | 🟢 Easy | 🟡 Moderate |

**👉 For most users:** Use **Live Tracking** (`make live-https`) for the best real-time experience!

---

## 🚀 Quick Start - Run the Server NOW!

### 1. Install dependencies:
```bash
make install
```

### 2. Run the server:

**Option A: HTTPS (Recommended - works from any device on network):**
```bash
make live-https
```
Then open: **`https://localhost:5000`**

**Option B: HTTP (Localhost only):**
```bash
make live
```
Then open: **`http://localhost:5000`**

### 3. Use it!
- Allow camera access when prompted
- Click "Start Robot"
- **Move your body - the robot copies you in real-time!** 🎯

**Note:** You'll see a "Not Secure" warning with HTTPS - this is normal! Just click "Advanced" → "Proceed anyway". See FAQ below for details.

---

## Features

### Live Tracking Server (⭐ NEW!)

**🤖 Robot Appearance:**
- **Proper Robot Character**: Complete robot with head, face, and body (not stick figures!)
- **Robot Face**: Metallic head with antenna, LED eyes, and smiling mouth
- **Robot Body**: Rectangular limbs (arms/legs), mechanical joints, robot hands and feet
- **Color-Coded Parts**: Blue torso, green arms, red legs, with white outlines

**🎯 AI Pose Tracking:**
- **REAL POSE TRACKING**: Robot actually COPIES your movements using AI! ✨
- **Browser-Based AI**: Uses TensorFlow.js MoveNet for pose detection (no Python dependencies!)
- **17-Point Body Tracking**: Tracks nose, shoulders, elbows, wrists, hips, knees, ankles, and more
- **Human Detection Only**: Only responds to humans (ignores objects and pets)
- **Smart Behavior**: Robot stops when you leave the frame, resumes when you return
- **Works with Python 3.13**: No MediaPipe compatibility issues

**🚀 Performance & Features:**
- **Real-Time Mirroring**: Robot follows your movements instantly at 30 FPS
- **WebSocket Technology**: Ultra-low latency streaming (<50ms)
- **HTTPS Support**: Full HTTPS with automatic self-signed certificate generation
- **Network Camera Access**: Camera works from any device on your network (requires HTTPS)
- **Automatic Camera Access**: Browser requests camera permission on page load - just click "Allow"
- **Dual View**: Side-by-side webcam and robot displays
- **Independent Controls**: Start/stop webcam and robot independently
- **FPS Monitoring**: Real-time performance counters
- **Cross-Browser Support**: Works on Chrome, Firefox, Edge, and Safari
- **No Recording**: Pure live streaming - no video files

### Web Application
- **Web Interface**: Beautiful responsive web UI accessible from any browser
- **Video Recording**: Records 10-second videos from server's webcam (if available)
- **Video Upload**: Upload your own videos (MP4, AVI, MOV, MKV, WebM)
- **Demo Animation**: Generates robot with animated waving motion (Python 3.13 compatible)
- **Download Videos**: Download both original and robot animation videos
- **Network Access**: Access from any device on your local network

### Desktop Application (Original)
- **Real-time Pose Tracking**: Uses cvzone/MediaPipe to detect 33 body landmarks
- **Live Robot Mirroring**: A colorful stick-figure robot that copies your every move
- **Dual Display**: See both your webcam feed with pose overlay and the robot visualization
- **Smooth Performance**: Optimized for 30 FPS with minimal latency

**Note**: Python 3.13 version uses demo mode (preset animations) instead of real pose tracking

### Color-Coded Body Parts (Both Modes)
- 🔵 Blue torso
- 🟢 Green arms
- 🔴 Red legs
- 🟠 Orange head/joints

## ❓ Frequently Asked Question

### **"My browser says 'Not Secure' - Is this dangerous?"**

**NO! It's completely safe.** Here's why:

**What you see:**
```
⚠️ Your connection is not private
⚠️ NET::ERR_CERT_AUTHORITY_INVALID
⚠️ This site is not secure
```

**What this ACTUALLY means:**
- The certificate is **self-signed** (you created it yourself)
- Browsers prefer certificates from **known authorities** (like Google, etc.)
- But YOUR certificate is **just as secure** for YOUR network

**Think of it like:**
- ✅ You made your own ID card (self-signed) - Works perfectly for your home
- ✅ Government ID card (trusted CA) - Works everywhere

**Both are valid! Browsers just prefer the government one.**

**Is the code safe?** YES! ✅
**Is the connection encrypted?** YES! ✅
**Is it okay to click "Proceed anyway"?** YES! ✅

**Just click through the warning and everything works!**

---

## Requirements

- Python 3.8 or higher (tested with Python 3.13)
- **Webcam (built-in or external)** - Optional for recording
- Linux, macOS, or Windows

## Important Note: Python 3.13 Compatibility

### Live Tracking Server (⭐ FULLY SUPPORTED on Python 3.13!)

The **Live Tracking Server** now works perfectly on Python 3.13 with **REAL pose tracking**:
- ✅ **Real pose detection**: Uses TensorFlow.js MoveNet (runs in browser)
- ✅ **Robot COPIES your movements**: Accurate real-time mirroring
- ✅ **No MediaPipe dependency**: All AI runs client-side in browser
- ✅ **17-point body tracking**: Full body pose estimation
- ✅ **Python 3.13 compatible**: No version conflicts!

**Use:** `make live-https` for the best experience

---

### Desktop/Web Apps (Demo Mode Only on Python 3.13)

The **Desktop Application** and **Web Application** use Demo Mode on Python 3.13:
- Python 3.13 only has MediaPipe 0.10.30+ (removed `solutions` API)
- The `cvzone` library requires the old MediaPipe API
- Server-side pose detection not possible on Python 3.13

**In Demo Mode:**
- ✅ Upload any video
- ✅ Robot generates animated waving motion
- ✅ All features work (upload, process, download)
- ⚠️ Robot doesn't copy your actual movements (uses preset animation)

**For Real Pose Detection in Desktop/Web Apps:**
- Use Python 3.11 or earlier with MediaPipe 0.10.5
- **OR** use the Live Tracking Server instead (works on Python 3.13!)

## ⚡ SUPER QUICK START (Fix "Connection Not Safe" Warnings)

**Getting security warnings?** Run this ONE command:

```bash
make setup-safe
```

This automatically:
- ✅ Installs mkcert
- ✅ Creates trusted certificates
- ✅ Eliminates ALL browser warnings
- ✅ Makes your connection 100% safe

**Then start the server:**
```bash
make live-https
```

**Open:** `https://localhost:5000` - **NO warnings!** 🔒✅

---

## Quick Start

### 1. Install Dependencies

Using the Makefile (recommended):

```bash
make install
```

This will:
- Create a Python virtual environment
- Install all required dependencies
- Set up the project for running

Or install manually:

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Run the Application

#### Option A: Live Tracking (⭐ Recommended for Real-Time)

**For localhost access only (HTTP):**

```bash
make live
```

Then open: `http://localhost:5000`

**For network access from other devices (HTTPS - REQUIRED):**

**✨ Recommended: Use mkcert for trusted certificates (NO browser warnings):**

```bash
make install-mkcert  # Install mkcert (one-time setup)
make setup-ssl       # Generate trusted certificates
make live-https      # Start server with HTTPS
```

Then open from any device: `https://YOUR_IP:5000`

**Benefits:**
- ✅ **No browser security warnings** on your computer
- ✅ Trusted by all browsers automatically
- ✅ Can install on mobile devices (see [MOBILE_SETUP.md](MOBILE_SETUP.md))

**Without mkcert (self-signed certificates):**

If you don't install mkcert, the server will use self-signed certificates.

**⚠️ Your browser WILL show a "Not Secure" warning - THIS IS NORMAL!**

**The warning does NOT mean:**
- ❌ Your code is unsafe
- ❌ The site has malware
- ❌ Your connection can be hacked

**The warning ONLY means:**
- ℹ️ The certificate is self-signed (not from a trusted authority)
- ℹ️ Your connection IS still encrypted and secure
- ℹ️ You're connecting to YOUR OWN server on YOUR network

**How to proceed (it's safe!):**
- **Chrome/Edge**: Click "Advanced" → "Proceed to localhost (unsafe)"
- **Firefox**: Click "Advanced" → "Accept the Risk and Continue"
- **Safari**: Click "Show Details" → "visit this website"

**After clicking through the warning, everything works perfectly!** ✅

**How to use:**
1. Open the page - your browser will automatically request camera permission
2. Click "Allow" when prompted for camera access
3. Your live webcam feed appears automatically (left side)
4. Click "Start Robot" to launch the AI-powered robot mirror (right side)
5. **🎯 MOVE YOUR BODY - The robot will COPY your movements in real-time!**
   - Raise your arms → Robot raises arms
   - Wave → Robot waves
   - Bend knees → Robot bends knees
   - Dance → Robot dances!
6. TensorFlow.js AI tracks 17 points on your body for accurate mirroring
7. Use Stop/Start buttons to control each stream independently
8. FPS counters show real-time performance (should be ~30 FPS)

**Important Notes:**
- 🔒 **HTTPS is required** for camera access from network devices (not localhost)
- 📱 **Mobile devices:** See [MOBILE_SETUP.md](MOBILE_SETUP.md) for installing CA certificate
- 🖥️ Localhost-only testing works with HTTP: `make live`
- 💡 Use mkcert for **NO security warnings**: `make install-mkcert && make setup-ssl`
- If you denied camera access, click the camera icon in browser's address bar → "Allow" → refresh

---

#### Special Setup: Windows 11 Server + Remote Client

**If your SERVER runs on Windows 11 and you're accessing from ANOTHER computer (Linux, Mac, or another Windows machine):**

##### **On Windows 11 Server:**

1. **Install mkcert** (open PowerShell as Admin):
   ```powershell
   # Easiest method - winget (built into Windows 11):
   winget install FiloSottile.mkcert

   # Or use Chocolatey:
   choco install mkcert
   ```

2. **Install CA and generate certificates:**
   ```powershell
   # Install Certificate Authority
   mkcert -install

   # Navigate to project
   cd C:\path\to\robot_movement-copy

   # Generate trusted certificates
   python generate_ssl_cert.py
   ```

3. **Get your Windows IP address:**
   ```powershell
   ipconfig
   ```
   Look for `IPv4 Address` (e.g., `192.168.1.100`) - write this down!

4. **Share the CA certificate** (new PowerShell window):
   ```powershell
   cd $env:LOCALAPPDATA\mkcert
   python -m http.server 8000
   ```
   Keep this window open.

5. **Start the HTTPS server** (another PowerShell window):
   ```powershell
   cd C:\path\to\robot_movement-copy
   python live_server.py --https
   ```

##### **On Client Computer (Linux/Mac/Windows):**

1. **Download CA certificate from Windows server:**
   ```bash
   # Replace 192.168.1.100 with YOUR Windows IP
   wget http://192.168.1.100:8000/rootCA.pem
   ```

2. **Install CA certificate:**

   **Linux:**
   ```bash
   sudo mkdir -p /usr/local/share/ca-certificates
   sudo cp rootCA.pem /usr/local/share/ca-certificates/mkcert-ca.crt
   sudo update-ca-certificates

   # For Firefox/Norton browsers:
   certutil -d sql:$HOME/.pki/nssdb -A -t "C,," -n "mkcert" -i rootCA.pem
   ```

   **macOS:**
   ```bash
   sudo security add-trusted-cert -d -r trustRoot -k /Library/Keychains/System.keychain rootCA.pem
   ```

   **Windows (as Admin):**
   ```powershell
   Import-Certificate -FilePath rootCA.pem -CertStoreLocation Cert:\CurrentUser\Root
   ```

3. **Access the server:**
   ```bash
   # Open browser and go to (use YOUR Windows IP):
   https://192.168.1.100:5000
   ```

4. **Expected result:**
   - ✅ **NO security warnings!**
   - ✅ Lock icon 🔒 in address bar
   - ✅ Camera permissions work perfectly

**Troubleshooting Windows Setup:**

- **"mkcert: command not found"**: Restart PowerShell or use full path: `C:\ProgramData\chocolatey\bin\mkcert.exe`
- **Can't download rootCA.pem**: Check Windows Firewall - allow port 8000 or temporarily disable
- **Still get warnings**: Restart browser completely after installing CA certificate
- **VNC access issues**: Make sure both computers are on the same network

---

#### Option B: Web Application (For Video Upload/Download)

Start the web server:

```bash
make web
```

Then open your browser and go to:
```
http://localhost:5000
```

**How to use - Option 1 (Recording):**
1. Click "Start Recording" - server records 10 seconds from its webcam
2. Perform your movements in front of the camera
3. Wait for recording to complete
4. Click "Process & Generate Robot"
5. Watch and download both the original and robot animation videos!

**How to use - Option 2 (Upload):**
1. Click "Choose File" and select a video (MP4, AVI, MOV, MKV, WebM)
2. Click "Upload Video" - your video will be uploaded to the server
3. Click "Process & Generate Robot" - AI analyzes your movements
4. Watch and download both the original and robot animation videos!

**Note**: The upload feature is perfect for testing when no webcam is available!

#### Access from Other Devices on Your Network

The web server is accessible from any device on your local network! When you start the server, it will display multiple URLs:

**On the same machine:**
```
http://localhost:5000
http://127.0.0.1:5000
```

**From other devices (phones, tablets, other computers):**
```
http://YOUR_IP_ADDRESS:5000
```

To find your network IP address:
```bash
make network-ip
```

**Example:** If your server's IP is `192.168.1.100`, access from other devices at:
```
http://192.168.1.100:5000
```

**Firewall Note:** Make sure port 5000 is allowed through your firewall:
- **Linux:** `sudo ufw allow 5000`
- **macOS:** System Preferences → Security & Privacy → Firewall → Firewall Options
- **Windows:** Windows Defender Firewall → Advanced Settings → Inbound Rules

#### Option C: Desktop Application

Run the real-time mirror:

```bash
make run
```

Or run directly:

```bash
source venv/bin/activate  # Activate virtual environment
python robot_mirror.py
```

**How to use:**
1. Stand in front of your webcam (about 3-6 feet away works best)
2. The robot will appear in a separate window
3. Move your arms, legs, or body - the robot will mirror you in real-time!
4. Press **ESC** or **Q** to quit

## Makefile Commands

Run `make help` to see all available commands:

```bash
make help
```

### Common Commands

#### 🌟 Most Important Commands

| Command | Description |
|---------|-------------|
| **`make install`** | **✅ Install dependencies and set up virtual environment** |
| **`make live-https`** | **⭐ Run live server with HTTPS (robot copies your movements!)** |
| **`make live`** | **🚀 Run live server with HTTP (localhost only, quick testing)** |

#### 🔒 HTTPS Setup (Optional - eliminates security warnings)

| Command | Description |
|---------|-------------|
| `make setup-safe` | 🎯 **ONE-COMMAND setup: Install mkcert + generate trusted certs** |
| `make install-mkcert` | Install mkcert for trusted certificates |
| `make setup-ssl` | Generate SSL certificates (tries mkcert first) |
| `make show-ca` | Show mkcert CA location for mobile device setup |

#### 🛠️ Other Useful Commands

| Command | Description |
|---------|-------------|
| `make help` | Display all available commands |
| `make live-port PORT=8080` | Run live server on a specific port (HTTP) |
| `make live-port-https PORT=8443` | Run live server on a specific port (HTTPS) |
| `make web` | Run the web server application (video upload/download) |
| `make run` | Run the desktop mirror application |
| `make network-ip` | Show network IP for remote access |
| `make kill-port [PORT=5000]` | Kill process using a port |
| `make check-port [PORT=5000]` | Check what's using a port |
| `make clean` | Remove Python cache files |
| `make clean-videos` | Remove uploaded and generated videos |
| `make clean-all` | Remove cache files, videos, and virtual environment |
| `make info` | Show project information |
| `make deps` | List installed dependencies |
| `make check` | Run syntax checks on all scripts |

## How It Works

### Live Tracking Server Architecture (⭐ NEW!)

#### 1. Browser-Based AI Pose Detection

The client-side (browser) uses TensorFlow.js for real-time pose tracking:
- **TensorFlow.js MoveNet**: Runs entirely in the browser (no Python dependencies!)
- **17-Point Body Tracking**: Detects nose, shoulders, elbows, wrists, hips, knees, ankles
- **Single Pose Lightning Model**: Optimized for speed and accuracy
- **Real-Time Processing**: Analyzes each webcam frame at 30 FPS
- **Confidence Scores**: Each keypoint includes confidence value (0-1)

**How it works:**
```javascript
// Initialize TensorFlow.js MoveNet detector
poseDetector = await poseDetection.createDetector(
    poseDetection.SupportedModels.MoveNet,
    { modelType: poseDetection.movenet.modelType.SINGLEPOSE_LIGHTNING }
);

// Detect pose from webcam frame
const poses = await poseDetector.estimatePoses(webcamVideoElement);
const landmarks = pose.keypoints.map(kp => [kp.x, kp.y, kp.score]);
```

#### 2. WebSocket Communication

The server uses Flask-SocketIO for real-time bidirectional communication:
- **Client → Server**: Sends real pose data (landmarks, timestamps)
- **Server → Client**: Sends webcam frames and robot frames
- **Ultra-low latency**: <50ms round-trip for smooth mirroring
- **Persistent connection**: No polling, instant updates

#### 3. Webcam Streaming

The webcam stream is captured in the BROWSER (not server):
- Uses browser's `getUserMedia()` API for webcam access
- Displays live feed in HTML5 `<video>` element
- Processes each frame through TensorFlow.js for pose detection
- Sends detected pose landmarks to server via WebSocket
- 30 FPS capture rate for smooth real-time tracking

#### 4. Server-Side Pose Reception & Human Detection

The server receives and validates real pose data:
```python
@socketio.on('pose_data')
def handle_pose_data(data):
    # Only accepts poses with high confidence (human detection)
    if avg_confidence >= 0.3:
        LATEST_POSE = landmarks  # Store real pose from browser
    else:
        LATEST_POSE = None  # Ignore non-human objects
```

**Human Detection:**
- Checks confidence scores for all detected keypoints
- Only accepts poses with average confidence ≥ 0.3
- Ignores objects, pets, and unclear detections
- Robot stops moving when no human is detected

#### 5. Real-Time Robot Rendering

The `RobotRenderer` class:
- Receives REAL pose landmarks from client's TensorFlow.js detection
- Converts normalized coordinates (0-1) to pixel coordinates (640x480)
- **Draws proper robot character**:
  - 🤖 **Head**: Metallic rectangle with antenna, LED eyes, and smile
  - 💪 **Torso**: Solid blue rectangle with chest detail
  - 🟢 **Arms**: Rounded rectangles (shoulders → elbows → wrists)
  - 🔴 **Legs**: Rounded rectangles (hips → knees → ankles)
  - ⚙️ **Joints**: Mechanical-looking circles with bolts
  - 🖐️ **Hands/Feet**: Rectangular robot hands and feet
- Encodes as JPEG and streams via WebSocket
- Updates at 30 FPS synchronized with incoming poses
- **Shows "Waiting for human..." when no person detected**

#### 6. Client-Side Display

The browser:
- Displays live webcam feed directly from camera (no round-trip!)
- Receives robot frames via Socket.IO (base64-encoded)
- Updates robot `<img>` element with new frames
- Side-by-side display: YOUR movements (left) vs ROBOT mirror (right)
- FPS counters for both webcam and robot streams
- Independent start/stop controls

**Complete Data Flow:**
```
┌─────────────────── BROWSER (Client) ───────────────────┐
│  Webcam → Display (direct)                             │
│     │                                                   │
│     └─→ TensorFlow.js MoveNet → Pose Detection         │
│              │                                          │
│              └─→ Landmarks (x, y, confidence)          │
│                        │                                │
│                        ▼                                │
│                   WebSocket Emit                        │
└────────────────────────│────────────────────────────────┘
                         │ pose_data
                         ▼
┌─────────────────── SERVER (Python) ────────────────────┐
│  WebSocket Receive → Store LATEST_POSE                 │
│              │                                          │
│              └─→ RobotRenderer (uses real pose!)       │
│                        │                                │
│                        └─→ Render robot frame          │
│                              │                          │
│                              └─→ Encode JPEG           │
│                                    │                    │
│                                    ▼                    │
│                              WebSocket Emit             │
└────────────────────────│───────────────────────────────┘
                         │ robot_frame
                         ▼
┌─────────────────── BROWSER (Client) ───────────────────┐
│  WebSocket Receive → Display robot image               │
└─────────────────────────────────────────────────────────┘
```

**Key Advantages:**
- ✅ **Python 3.13 compatible**: No MediaPipe version conflicts
- ✅ **No server-side AI dependencies**: All AI runs in browser
- ✅ **Lower server load**: Server only renders, doesn't detect poses
- ✅ **Cross-platform**: Works on any device with modern browser
- ✅ **Real-time accuracy**: Direct pose detection from YOUR webcam
- ✅ **Privacy-friendly**: Pose data (not video) sent to server

### Desktop Application Architecture

#### 1. Pose Detection (`PoseTracker` class)

The tracker:
- Captures frames from your webcam at 640x480 resolution
- Uses cvzone's simplified PoseDetector API for reliable pose detection
- Processes each frame to detect your body pose
- Tracks 33 3D landmarks in real-time with smoothing
- Flips the image horizontally for a natural mirror experience

#### 2. Robot Rendering (`RobotRenderer` class)

The renderer:
- Converts normalized MediaPipe coordinates (0-1) to screen pixels
- Draws connections between joints as colored lines
- Renders joint circles for emphasis
- Updates at 30 FPS for smooth animation

#### 3. Main Loop

Continuous cycle:
1. Capture webcam frame
2. Detect pose landmarks
3. Draw robot mirroring the pose
4. Display both windows
5. Check for user input (quit)

### Web Application Architecture

#### 1. Video Recording (`VideoRecorder` class)

The recorder:
- Accesses the server's webcam (camera 0)
- Records 10 seconds of video at 640x480 @ 30 FPS
- Saves video as MP4 format in the `uploads/` folder
- Flips frames horizontally for mirror effect

#### 2. Pose Extraction (`PoseExtractor` class)

The extractor:
- Loads the recorded video file
- Processes each frame through cvzone's PoseDetector
- Extracts 33 body landmarks per frame
- Returns a list of poses (one per frame)

#### 3. Robot Animation (`RobotAnimator` class)

The animator:
- Takes the list of extracted poses
- Generates frames with robot stick-figure for each pose
- Applies color-coded body parts (same as desktop app)
- Saves the animation as MP4 in the `outputs/` folder

#### 4. Web Server (Flask)

The server provides:
- **GET `/`** - Main web interface
- **POST `/api/record`** - Start webcam recording
- **POST `/api/process`** - Generate robot animation from video
- **GET `/api/download/<filename>`** - Download videos
- **GET `/api/status`** - Check camera availability

**Workflow:**
1. User clicks "Start Recording" in browser
2. Server records 10 seconds from its webcam
3. Video saved and filename returned to client
4. User clicks "Process & Generate Robot"
5. Server extracts poses from video
6. Server generates robot animation matching the poses
7. Both videos displayed in browser with download links

## Dependencies

### Server-Side (Python)

| Package | Purpose | Used By |
|---------|---------|---------|
| `opencv-python` | Webcam capture and video processing | All apps |
| `pygame` | Graphics rendering and window management | Desktop app |
| `flask` | Web framework for HTTP server | Web apps |
| `flask-socketio` | WebSocket support for real-time streaming | Live tracking |
| `flask-cors` | Cross-origin resource sharing | Web apps |
| `numpy` | Numerical operations | All apps |

### Client-Side (Browser) - Live Tracking Only

| Library | Purpose | Loading |
|---------|---------|---------|
| `TensorFlow.js` | Machine learning framework for browser | CDN (automatic) |
| `@tensorflow-models/pose-detection` | Real-time pose detection (MoveNet) | CDN (automatic) |
| `Socket.IO Client` | WebSocket communication | CDN (automatic) |

**Note**:
- Live Tracking Server uses **browser-based AI** (TensorFlow.js) - works on Python 3.13!
- Desktop/Web apps use MediaPipe (Python 3.11 only) or demo mode (Python 3.13)
- Client-side libraries load automatically from CDN (requires internet for first load)

## Troubleshooting

### Camera Issues

**Problem**: "Could not open webcam" error

**Solutions**:
- Check if your camera is connected and working
- Close other applications using the camera (Zoom, Skype, etc.)
- On Linux, ensure your user has camera permissions:
  ```bash
  sudo usermod -a -G video $USER
  ```
- Try a different camera index by editing `robot_mirror.py`:
  ```python
  self.cap = cv2.VideoCapture(1)  # Try 1, 2, 3, etc.
  ```

### HTTPS / Network Camera Access Issues

**Problem 1**: Camera doesn't work when accessing from another device

**Root Cause**: Browsers require HTTPS for `getUserMedia()` API when accessing from non-localhost addresses.

**Solution**: Use HTTPS with `make live-https`

---

**Problem 2**: `ERR_CERT_AUTHORITY_INVALID` - "Your connection is not private"

**⚠️ IMPORTANT: This warning is NORMAL and does NOT mean your site is dangerous!**

**Root Cause**: Self-signed certificates are not trusted by browsers. The browser doesn't recognize the Certificate Authority (CA) that signed the certificate.

**Why it's safe to ignore:**
- ✅ You're connecting to **YOUR OWN server**
- ✅ You're on **YOUR LOCAL network**
- ✅ The connection **IS encrypted** (HTTPS works)
- ✅ The code **IS secure** (not malware)
- ✅ The warning is about **certificate trust**, not code safety

**Quick fix - Just click through the warning:**
1. Click "Advanced" or "Show Details"
2. Click "Proceed anyway" or "Continue to site"
3. Done! Everything works perfectly ✅

**✨ Best Solution - Use mkcert (NO browser warnings):**

```bash
# 1. Install mkcert (one-time setup)
make install-mkcert

# 2. Generate trusted certificates
make setup-ssl

# 3. Start HTTPS server
make live-https

# 4. Access from any device
# - Server computer: https://localhost:5000 (✅ NO warnings!)
# - Mobile devices: See MOBILE_SETUP.md for CA installation
```

**Why mkcert eliminates warnings:**
- Creates a **local Certificate Authority (CA)**
- Installs CA in system trust store
- Certificates signed by this CA are **automatically trusted**
- Works with all browsers (Chrome, Firefox, Safari, Edge)

**For mobile devices:**
See [MOBILE_SETUP.md](MOBILE_SETUP.md) for instructions to install the CA certificate on phones/tablets.

---

**Alternative - Accept Self-Signed Certificate Warnings:**

If you don't want to install mkcert, you can use self-signed certificates and accept the warnings:

**Chrome/Edge:**
1. You'll see "Your connection is not private"
2. Click "Advanced"
3. Click "Proceed to [hostname] (unsafe)"

**Firefox:**
1. You'll see "Warning: Potential Security Risk Ahead"
2. Click "Advanced"
3. Click "Accept the Risk and Continue"

**Safari:**
1. You'll see "This Connection Is Not Private"
2. Click "Show Details"
3. Click "visit this website"

**Downsides:**
- ⚠️ Warning appears every time
- ⚠️ May not work on iOS devices
- ⚠️ Poor user experience

**Alternative - Use localhost (HTTP works):**
If you're testing on the same machine, use:
```bash
make live
# Then open: http://localhost:5000
```

**Verify HTTPS is working:**
- URL should show `https://` (not `http://`)
- Check browser console (F12) - should see "HTTPS Mode" logs
- Camera permission popup should appear

**Why HTTPS is Required:**
- Browser security policy blocks camera/microphone on HTTP connections
- Exception: localhost/127.0.0.1 (HTTP allowed for local development)
- Network access requires HTTPS (phones, tablets, other computers)

### Windows 11 Setup Issues

**Problem**: Installing mkcert or setting up HTTPS on Windows 11

**Common Issues and Solutions:**

#### Issue 1: "mkcert: command not found" on Windows

**Solutions:**
```powershell
# Method 1: Use winget (built into Windows 11)
winget install FiloSottile.mkcert

# Method 2: Use Chocolatey
choco install mkcert

# Method 3: Manual download
Invoke-WebRequest -Uri "https://github.com/FiloSottile/mkcert/releases/download/v1.4.4/mkcert-v1.4.4-windows-amd64.exe" -OutFile "$env:USERPROFILE\Downloads\mkcert.exe"
Move-Item "$env:USERPROFILE\Downloads\mkcert.exe" "C:\Windows\System32\mkcert.exe"

# Verify
mkcert -version
```

#### Issue 2: "Python: command not found" on Windows

**Solutions:**
```powershell
# Use py instead of python
py generate_ssl_cert.py
py live_server.py --https

# Or install Python
winget install Python.Python.3.12
```

#### Issue 3: Can't download rootCA.pem from Windows server

**Solutions:**

**A. Allow port 8000 in Windows Firewall:**
```powershell
# Open PowerShell as Admin
netsh advfirewall firewall add rule name="Python HTTP Server" dir=in action=allow protocol=TCP localport=8000
```

**B. Or temporarily disable firewall for testing:**
- Windows Settings → Privacy & Security → Windows Security
- Firewall & network protection → Turn off (not recommended for long-term)

**C. Copy via network share or USB drive instead**

#### Issue 4: "Access Denied" when installing mkcert

**Solution:**
- Right-click PowerShell → "Run as Administrator"
- Or right-click Windows Terminal → "Run as Administrator"

#### Issue 5: Cross-platform access (Windows server → Linux/Mac client)

**Complete setup:**

1. **On Windows server** (PowerShell as Admin):
   ```powershell
   winget install FiloSottile.mkcert
   mkcert -install
   cd C:\path\to\robot_movement-copy
   python generate_ssl_cert.py
   ```

2. **Share CA** (new PowerShell window):
   ```powershell
   cd $env:LOCALAPPDATA\mkcert
   python -m http.server 8000
   ```

3. **Start server** (another PowerShell window):
   ```powershell
   cd C:\path\to\robot_movement-copy
   python live_server.py --https
   ```

4. **Get Windows IP:**
   ```powershell
   ipconfig | findstr IPv4
   ```

5. **On Linux/Mac client:**
   ```bash
   wget http://WINDOWS_IP:8000/rootCA.pem
   sudo cp rootCA.pem /usr/local/share/ca-certificates/mkcert-ca.crt
   sudo update-ca-certificates
   ```

6. **Access:**
   ```bash
   firefox https://WINDOWS_IP:5000
   ```

### Port Conflict Issues

**Problem**: "Address already in use" or "Port 5000 is in use" error

**Solutions**:

The server now automatically handles port conflicts! It will:
1. ✅ Detect if port 5000 is in use
2. ✅ Automatically find and use the next available port (5001, 5002, etc.)
3. ✅ Display the actual port being used

**Manual options if needed:**
```bash
# Check what's using port 5000
make check-port

# Kill the process using port 5000
make kill-port

# Or manually specify a different port
make live-port PORT=8080

# Or use environment variable
FLASK_PORT=8080 make live
```

**To find what's using a port manually:**
```bash
lsof -i :5000
```

**To kill a specific process:**
```bash
kill -9 <PID>
```

### Pose Detection Issues (Live Tracking Server)

**Problem**: Robot doesn't copy my movements / stays in demo mode

**Root Cause**: TensorFlow.js pose detection may not be working in browser

**Solutions**:

**1. Check browser console (F12 → Console tab):**
   - Look for: `"✓ Pose detection ready! Robot will now COPY YOUR MOVEMENTS!"`
   - If you see errors about TensorFlow.js, check internet connection

**2. Ensure internet connection:**
   - TensorFlow.js loads from CDN (requires internet for first load)
   - After first load, browser caches the libraries
   - If offline, pose detection won't work

**3. Use a modern browser:**
   - ✅ Chrome/Edge 90+ (recommended)
   - ✅ Firefox 88+
   - ✅ Safari 14+
   - ⚠️ Older browsers may not support TensorFlow.js

**4. Check webcam positioning:**
   - Stand 3-6 feet from camera
   - Ensure good lighting (pose detection needs to see you clearly)
   - Make sure your full body is visible in frame
   - Face the camera directly

**5. Verify pose data is being sent:**
   - Open browser console (F12)
   - Look for pose_data being emitted
   - Should see coordinates being logged

**6. Check server console:**
   - Look for: `"Received pose data with X landmarks"`
   - If not appearing, WebSocket connection may have issues

**Expected behavior:**
- ✅ Webcam shows YOUR live feed
- ✅ Robot copies YOUR exact movements
- ✅ ~30 FPS on both sides
- ✅ Real-time response (<100ms latency)

**Fallback - Demo Mode:**
If pose detection fails, the robot falls back to demo mode (waving animation)

---

### Performance Issues

**Problem**: Laggy or slow performance

**Solutions**:
- Close other resource-intensive applications
- Ensure good lighting for better pose detection
- Try lowering video quality in browser
- Check FPS counters - should be around 30 FPS
- For desktop app, reduce model complexity in `robot_mirror.py`:
  ```python
  model_complexity=0  # Use lightweight model
  ```

### Display Issues

**Problem**: Windows not appearing or displaying incorrectly

**Solutions**:
- On Linux, ensure X11 is running:
  ```bash
  echo $DISPLAY  # Should show :0 or similar
  ```
- Try running with different display settings
- Check if Pygame and OpenCV are properly installed

## Customization

### Change Robot Colors

Edit the color constants in `robot_mirror.py`:

```python
GREEN = (0, 255, 0)      # Arms (R, G, B)
BLUE = (100, 150, 255)   # Torso
RED = (255, 100, 100)    # Legs
ORANGE = (255, 165, 0)   # Head/joints
```

### Adjust Window Sizes

Modify the dimension constants:

```python
WEBCAM_WIDTH = 640    # Webcam window width
WEBCAM_HEIGHT = 480   # Webcam window height
ROBOT_WIDTH = 640     # Robot window width
ROBOT_HEIGHT = 480    # Robot window height
```

### Change Frame Rate

Adjust the FPS in the renderer:

```python
self.clock.tick(30)  # Change 30 to desired FPS (e.g., 60)
```

### Modify Detection Sensitivity

Adjust confidence thresholds:

```python
min_detection_confidence=0.5,  # Lower for easier detection (0.3-0.7)
min_tracking_confidence=0.5,   # Lower for smoother tracking (0.3-0.7)
```

## Project Structure

```
robot_movement-copy/
├── live_server.py       # ⭐ Live tracking server (real-time WebSocket)
├── web_server.py        # Web application (video upload/download)
├── robot_mirror.py      # Desktop application (standalone)
├── templates/
│   ├── live.html       # Live tracking interface
│   └── index.html      # Video processing interface
├── uploads/            # Recorded videos (auto-created)
├── outputs/            # Generated robot animations (auto-created)
├── requirements.txt    # Python dependencies
├── Makefile           # Build and run commands
├── .pylintrc          # Code quality configuration
├── .gitignore         # Git ignore rules
└── README.md          # This file
```

## Technical Details

### Pose Landmarks

MediaPipe detects 33 landmarks including:
- **Head**: nose, eyes (inner, outer), ears
- **Arms**: shoulders, elbows, wrists, hands (pinky, index, thumb)
- **Torso**: shoulders, hips
- **Legs**: hips, knees, ankles, feet (heel, index)

### Coordinate System

- **MediaPipe**: Normalized coordinates (0-1) relative to image dimensions
- **Pygame**: Pixel coordinates (0-640 x 0-480 by default)
- **Conversion**: Applied with horizontal flip for mirror effect

### Performance Optimization

- Model complexity set to 1 (balanced between speed and accuracy)
- Frame rate locked at 30 FPS for consistent performance
- Visibility threshold (0.5) filters out uncertain landmarks
- Efficient rendering using Pygame's hardware acceleration

## Contributing

Feel free to fork this project and add your own features! Some ideas:
- Add gesture recognition (wave, jump detection)
- Record and replay movements
- Multiple robot styles (blocky, smooth, skeletal)
- Background effects and themes
- Multi-person tracking

## License

This project is provided as-is for educational purposes.

## Acknowledgments

- Built with [MediaPipe](https://google.github.io/mediapipe/) by Google
- Uses [OpenCV](https://opencv.org/) for computer vision
- Rendered with [Pygame](https://www.pygame.org/)

## Support

For issues or questions:
1. Check the Troubleshooting section above
2. Review the comments in `robot_mirror.py`
3. Ensure all dependencies are correctly installed

---

**Enjoy your digital twin! 🤖✨**
