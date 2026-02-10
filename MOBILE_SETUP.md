# Mobile Device Setup Guide 📱

This guide explains how to access the Robot Mirror live tracking server from mobile devices (phones and tablets) **without browser security warnings**.

## Why This Is Needed

Browsers require **HTTPS** for camera access. When you use **self-signed certificates**, mobile browsers show security warnings like:

```
⚠️ Your connection is not private
NET::ERR_CERT_AUTHORITY_INVALID
```

**Solution:** Install the mkcert Certificate Authority (CA) on your mobile device so it trusts the certificates.

---

## Prerequisites

1. **Server is running with mkcert certificates:**
   ```bash
   make install-mkcert  # Install mkcert
   make setup-ssl       # Generate trusted certificates
   make live-https      # Start HTTPS server
   ```

2. **Find your server's IP address:**
   ```bash
   make network-ip
   ```
   Example output: `http://192.168.50.177:5000`

---

## Step 1: Get the CA Certificate

On your **server computer**, run:

```bash
make show-ca
```

This shows the location of `rootCA.pem`, for example:
```
/home/username/.local/share/mkcert/rootCA.pem
```

---

## Step 2: Transfer CA Certificate to Mobile Device

### **Option A: Email**
```bash
# Email the CA certificate to yourself
CA_PATH=$(mkcert -CAROOT)
# Attach $CA_PATH/rootCA.pem to an email
```

### **Option B: Cloud Storage**
- Upload `rootCA.pem` to Google Drive, Dropbox, or iCloud
- Download on your mobile device

### **Option C: HTTP File Server (Quick & Easy)**

On your server:
```bash
# Serve the CA certificate via HTTP
CA_PATH=$(mkcert -CAROOT)
cd "$CA_PATH"
python3 -m http.server 8000
```

On your mobile device:
- Open browser
- Navigate to: `http://YOUR_SERVER_IP:8000`
- Download `rootCA.pem`

### **Option D: QR Code**

Generate a QR code with the download URL:
```bash
# Install qrencode
sudo apt-get install qrencode  # Ubuntu/Debian
brew install qrencode          # macOS

# Generate QR code
CA_PATH=$(mkcert -CAROOT)
cd "$CA_PATH"
python3 -m http.server 8000 &
qrencode -t ANSI "http://$(hostname -I | awk '{print $1}'):8000/rootCA.pem"
```

Scan the QR code with your phone to download the certificate.

---

## Step 3: Install CA Certificate on Your Device

### 📱 iOS (iPhone/iPad)

1. **Download `rootCA.pem`** using one of the methods above

2. **Install Profile:**
   - iOS will prompt: "Profile Downloaded"
   - Tap "Close"

3. **Go to Settings:**
   - Settings → General → VPN & Device Management
   - Or: Settings → General → Profiles

4. **Install the Profile:**
   - Tap on "mkcert ..." profile
   - Tap "Install" (top right)
   - Enter your passcode
   - Tap "Install" again (confirmation)
   - Tap "Done"

5. **Enable Full Trust:** ⚠️ **IMPORTANT**
   - Settings → General → About
   - Scroll down to "Certificate Trust Settings"
   - Enable full trust for "mkcert ..." certificate
   - Tap "Continue" to confirm

6. **Verify:**
   - Open Safari
   - Go to `https://YOUR_SERVER_IP:5000`
   - Should load without warnings! ✅

### 🤖 Android

1. **Download `rootCA.pem`** using one of the methods above

2. **Install Certificate:**
   - **Android 11+:**
     - Settings → Security → Encryption & credentials
     - Tap "Install a certificate"
     - Tap "CA certificate"
     - Tap "Install anyway"
     - Browse to Downloads and select `rootCA.pem`

   - **Android 10 and earlier:**
     - Settings → Security → Install from storage
     - Browse to Downloads and select `rootCA.pem`
     - Name it "mkcert CA" or similar
     - Tap "OK"

3. **Set Screen Lock (if prompted):**
   - Android requires a PIN/pattern/password for user certificates

4. **Verify:**
   - Open Chrome or Firefox
   - Go to `https://YOUR_SERVER_IP:5000`
   - Should load without warnings! ✅

---

## Step 4: Access the Live Tracking Server

1. **Ensure server is running:**
   ```bash
   make live-https
   ```

2. **On your mobile device:**
   - Open browser (Safari, Chrome, Firefox)
   - Navigate to: `https://YOUR_SERVER_IP:5000`
   - Example: `https://192.168.50.177:5000`

3. **Grant Camera Permission:**
   - Browser will request camera access
   - Tap "Allow"
   - Your mobile camera feed appears! 📸

4. **Watch the robot mirror your movements!** 🤖

---

## Troubleshooting

### Issue 1: "Certificate not trusted" on mobile

**Solution:**
- iOS: Ensure you enabled "Certificate Trust Settings" (Step 5 above)
- Android: Reinstall the certificate as a "CA certificate" (not "User certificate")

### Issue 2: "Connection refused" or "Can't reach this page"

**Check:**
1. Server is running: `make live-https`
2. Both devices on same network (Wi-Fi)
3. Firewall allows port 5000:
   ```bash
   # Linux
   sudo ufw allow 5000

   # macOS
   # System Preferences → Security & Privacy → Firewall → Firewall Options
   ```
4. Use correct IP address: `make network-ip`

### Issue 3: Camera permission still denied

**Solution:**
1. Check browser URL shows `https://` (not `http://`)
2. Check for lock icon in address bar (indicates HTTPS)
3. Clear browser cache and cookies
4. Try another browser (Safari, Chrome, Firefox)

### Issue 4: Certificate expired

mkcert certificates are valid for 825 days (~2.25 years). To regenerate:

```bash
rm -rf ssl/
make setup-ssl
```

---

## Security Notes

### Is this secure?

**For local network use: YES ✅**

- mkcert creates a **local Certificate Authority**
- CA is only trusted on devices where you installed it
- Perfect for home/office networks
- Protects against eavesdropping on your LAN

**For production/internet: NO ❌**

- Don't expose the server to the internet with mkcert certificates
- For production, use Let's Encrypt or another public CA
- mkcert is for **development and local networks only**

### Protecting the CA Private Key

The CA private key (`rootCA-key.pem`) allows creating trusted certificates. **Keep it secure:**

```bash
# Check CA location
make show-ca

# Permissions (should be 600)
ls -l $(mkcert -CAROOT)
```

**Never:**
- ❌ Share `rootCA-key.pem` with anyone
- ❌ Commit CA files to git (already in .gitignore)
- ❌ Upload CA files to cloud storage
- ❌ Email the CA private key

**Safe to share:**
- ✅ `rootCA.pem` (CA certificate, no private key)
- ✅ `cert.pem` (server certificate)

---

## Quick Reference

### Server Commands

```bash
make install-mkcert   # Install mkcert
make setup-ssl        # Generate certificates
make show-ca          # Get CA location for mobile
make live-https       # Start HTTPS server
make network-ip       # Show server IP
```

### File Locations

```bash
# Server certificates
./ssl/cert.pem        # Server certificate
./ssl/key.pem         # Server private key

# CA certificates (varies by OS)
~/.local/share/mkcert/rootCA.pem      # Linux
~/Library/Application Support/mkcert/rootCA.pem  # macOS
C:\Users\<user>\AppData\Local\mkcert\rootCA.pem  # Windows
```

### URLs

- **Server computer:** `https://localhost:5000`
- **Mobile devices:** `https://192.168.x.x:5000`
- **Check IP:** `make network-ip`

---

## Alternative: Accept Browser Warnings (Not Recommended)

If you can't install the CA certificate, you can bypass warnings manually:

**iOS Safari:**
- Tap "Show Details" → "visit this website"
- **Note:** Camera may still not work due to iOS security

**Android Chrome:**
- Tap "Advanced" → "Proceed to [IP] (unsafe)"
- Camera should work, but warning persists

**This is NOT recommended** because:
- ❌ Warnings appear every time
- ❌ No guarantee camera will work on iOS
- ❌ Poor user experience

**Installing the CA is much better!**

---

## Summary

1. ✅ Install mkcert on server: `make install-mkcert`
2. ✅ Generate certificates: `make setup-ssl`
3. ✅ Get CA location: `make show-ca`
4. ✅ Copy `rootCA.pem` to mobile device
5. ✅ Install CA on mobile (Settings → Security/Profiles)
6. ✅ iOS: Enable Certificate Trust Settings
7. ✅ Start server: `make live-https`
8. ✅ Access from mobile: `https://YOUR_IP:5000`
9. ✅ Grant camera permission
10. ✅ Enjoy! 🎉

**No more certificate warnings! The camera just works!** 📱📸🤖
