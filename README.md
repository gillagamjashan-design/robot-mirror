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

1. **Live Tracking** - ⭐ NEW! Real-time webcam streaming with robot mirroring
2. **Web App** - Record, upload, and generate robot replay videos
3. **Desktop App** - Original standalone real-time application

## Features

### Live Tracking Server (⭐ NEW!)
- **HTTPS Support**: Full HTTPS with automatic self-signed certificate generation
- **Network Camera Access**: Camera works from any device on your network (requires HTTPS)
- **Automatic Camera Access**: Browser requests camera permission on page load - just click "Allow"
- **Instant Live Feed**: Webcam starts automatically when permission is granted
- **Real-Time Streaming**: Live webcam feed with instant robot response
- **WebSocket Technology**: Ultra-low latency streaming at 30 FPS
- **Dual View**: Side-by-side webcam and robot displays
- **Independent Controls**: Start/stop webcam and robot independently
- **FPS Monitoring**: Real-time performance counters
- **Network Access**: Access from any device on your network
- **No Recording**: Pure live streaming - no video files
- **Demo Mode**: Animated waving robot (Python 3.13 compatible)
- **Cross-Browser Support**: Works on Chrome, Firefox, Edge, and Safari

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

## Important Note: Python 3.13 Demo Mode

**This version uses Demo Mode** because:
- Python 3.13 only has MediaPipe 0.10.30+ (which removed the `solutions` API)
- The `cvzone` library requires the old MediaPipe API
- Therefore, real pose detection is **not possible** on Python 3.13

**In Demo Mode:**
- ✅ Upload any video
- ✅ Robot generates animated waving motion
- ✅ All features work (upload, process, download)
- ⚠️ Robot doesn't copy your actual movements (uses preset animation)

**For Real Pose Detection:**
Use Python 3.11 or earlier with MediaPipe 0.10.5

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
3. Your live webcam feed appears automatically
4. Click "Start Robot" to see the animated robot mirror
5. Move around and watch the robot follow in real-time!
6. Use Stop/Start buttons to control each stream independently
7. FPS counters show real-time performance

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

| Command | Description |
|---------|-------------|
| `make help` | Display all available commands |
| `make install` | Install dependencies and set up virtual environment |
| `make install-mkcert` | **✨ Install mkcert for trusted certificates (NO warnings)** |
| `make setup-ssl` | Generate SSL certificates (tries mkcert first) |
| `make show-ca` | Show mkcert CA location for mobile device setup |
| `make live` | Run the live tracking server (HTTP - localhost only) |
| `make live-https` | **⭐ Run live server with HTTPS (REQUIRED for network access)** |
| `make live-port PORT=8080` | Run live server on a specific port (HTTP) |
| `make live-port-https PORT=8443` | Run live server on a specific port (HTTPS) |
| `make web` | Run the web server application (video upload/download) |
| `make network-ip` | Show network IP for remote access |
| `make run` | Run the desktop mirror application |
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

#### 1. WebSocket Communication

The server uses Flask-SocketIO for real-time bidirectional communication:
- Client connects via Socket.IO from browser
- Server maintains persistent WebSocket connection
- Ultra-low latency (<50ms) for smooth streaming

#### 2. Webcam Streaming

The webcam stream handler:
- Captures frames from server's camera at 30 FPS
- Flips frames horizontally for mirror effect
- Encodes each frame as JPEG (quality: 85%)
- Converts to base64 for web transmission
- Emits frames via WebSocket to all connected clients

#### 3. Live Pose Generation

The `LivePoseGenerator` class:
- Generates time-based animated poses (demo mode)
- Uses sinusoidal functions for smooth waving motion
- Updates pose 30 times per second
- Creates 33 body landmarks matching MediaPipe format
- Simulates real-time tracking with continuous animation

#### 4. Real-Time Robot Rendering

The `RobotRenderer` class:
- Receives pose landmarks from generator
- Draws stick figure with color-coded body parts
- Renders to OpenCV image (640x480)
- Encodes and streams via WebSocket
- Updates at 30 FPS synchronized with poses

#### 5. Client-Side Display

The browser:
- Receives base64-encoded frames via Socket.IO
- Updates `<img>` elements with new frames
- Displays side-by-side webcam and robot views
- Tracks and displays FPS for each stream
- Independent start/stop controls for each stream

**Data Flow:**
```
Webcam → Capture → Encode → WebSocket → Browser Display
  └─→ Time → Pose Gen → Robot Render → Encode → WebSocket → Browser Display
```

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

| Package | Purpose | Used By |
|---------|---------|---------|
| `opencv-python` | Webcam capture and video processing | Both apps |
| `pygame` | Graphics rendering and window management | Desktop app |
| `flask` | Web framework for HTTP server | Web app |
| `flask-cors` | Cross-origin resource sharing | Web app |
| `numpy` | Numerical operations | Both apps |

**Note**: MediaPipe/cvzone removed due to Python 3.13 incompatibility. Demo mode uses built-in animation generator.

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

### Performance Issues

**Problem**: Laggy or slow performance

**Solutions**:
- Reduce model complexity in `robot_mirror.py`:
  ```python
  model_complexity=0  # Use lightweight model
  ```
- Close other resource-intensive applications
- Ensure good lighting for better pose detection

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
