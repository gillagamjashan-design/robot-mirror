#!/usr/bin/env python3
"""
Generate SSL certificate for HTTPS server using mkcert or self-signed fallback.
This allows camera access from network devices (browsers require HTTPS for getUserMedia).

Recommended: Use mkcert for locally-trusted certificates (no browser warnings)
Fallback: Use self-signed certificates (browser will show security warning)
"""

import os
import sys
import subprocess
from datetime import datetime, timedelta
from pathlib import Path


def get_local_ip():
    """Get the local IP address."""
    import socket
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.connect(("8.8.8.8", 80))
        local_ip = sock.getsockname()[0]
        sock.close()
        return local_ip
    except OSError:
        return "127.0.0.1"


def check_mkcert_installed():
    """Check if mkcert is installed."""
    try:
        result = subprocess.run(
            ['mkcert', '-version'],
            capture_output=True,
            text=True,
            timeout=5
        )
        return result.returncode == 0
    except (FileNotFoundError, subprocess.SubprocessError):
        return False


def install_mkcert_ca():
    """Install mkcert CA into system trust store."""
    try:
        result = subprocess.run(
            ['mkcert', '-install'],
            capture_output=True,
            text=True,
            timeout=30
        )
        if result.returncode == 0:
            print("✅ mkcert CA installed in system trust store")
            return True
        else:
            print(f"⚠️  mkcert CA installation failed: {result.stderr}")
            return False
    except (FileNotFoundError, subprocess.SubprocessError) as error:
        print(f"⚠️  Error installing mkcert CA: {error}")
        return False


def generate_mkcert_certificate():
    """
    Generate locally-trusted certificate using mkcert.
    This creates certificates that browsers trust without warnings.

    Returns:
        (cert_file, key_file) if successful, (None, None) otherwise
    """
    ssl_dir = Path(__file__).parent / 'ssl'
    ssl_dir.mkdir(exist_ok=True)

    cert_file = ssl_dir / 'cert.pem'
    key_file = ssl_dir / 'key.pem'

    # Get local IP for SAN (Subject Alternative Name)
    local_ip = get_local_ip()

    print("\n" + "=" * 70)
    print("🔒 Generating Locally-Trusted Certificate (mkcert)")
    print("=" * 70)
    print(f"\nCreating certificate for:")
    print(f"  • localhost")
    print(f"  • 127.0.0.1")
    print(f"  • {local_ip}")
    print("")

    try:
        # Install CA first
        print("Installing mkcert CA in system trust store...")
        install_mkcert_ca()

        # Generate certificate
        cmd = [
            'mkcert',
            '-cert-file', str(cert_file),
            '-key-file', str(key_file),
            'localhost',
            '127.0.0.1',
            local_ip,
            '*.local'
        ]

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=30
        )

        if result.returncode == 0:
            print("\n" + "=" * 70)
            print("✅ Locally-Trusted Certificate Generated Successfully!")
            print("=" * 70)
            print(f"\n📄 Certificate: {cert_file}")
            print(f"🔑 Private Key: {key_file}")
            print(f"🔐 Certificate Authority: Local mkcert CA")
            print("\n" + "=" * 70)
            print("✅ NO BROWSER WARNINGS on this computer!")
            print("=" * 70)
            print("\n✅ This certificate is trusted by:")
            print("  • Chrome, Edge, Safari on this computer")
            print("  • Firefox on this computer")
            print("  • Any browser on this computer")
            print("\n" + "=" * 70)
            print("📱 To use on OTHER DEVICES (phones, tablets, etc.):")
            print("=" * 70)
            print("\n1. Get the CA certificate:")
            print("   mkcert -CAROOT")
            print("   (This shows where the CA files are)")
            print("\n2. Copy rootCA.pem to your mobile device")
            print("\n3. Install on each device:")
            print("   • iOS: Settings → General → VPN & Device Management → Install Profile")
            print("   • Android: Settings → Security → Install from storage")
            print("   • Windows: Double-click rootCA.pem → Install Certificate")
            print("   • macOS: Double-click rootCA.pem → Add to Keychain")
            print("\n4. After installing, restart browser and access:")
            print(f"   https://{local_ip}:5000")
            print("\n" + "=" * 70)
            print("\n💡 Tip: Run 'make show-ca' to see CA certificate location")
            print("=" * 70 + "\n")

            return str(cert_file), str(key_file)
        else:
            print(f"\n⚠️  mkcert failed: {result.stderr}")
            return None, None

    except subprocess.TimeoutExpired:
        print("\n⚠️  mkcert command timed out")
        return None, None
    except Exception as error:
        print(f"\n⚠️  Error running mkcert: {error}")
        return None, None


def generate_self_signed_cert():
    """
    Generate self-signed SSL certificate using OpenSSL.
    Creates cert.pem and key.pem in the ssl/ directory.
    """
    # Create ssl directory
    ssl_dir = Path(__file__).parent / 'ssl'
    ssl_dir.mkdir(exist_ok=True)

    cert_file = ssl_dir / 'cert.pem'
    key_file = ssl_dir / 'key.pem'

    # Check if certificates already exist
    if cert_file.exists() and key_file.exists():
        print("=" * 70)
        print("✅ SSL Certificates already exist:")
        print(f"   Certificate: {cert_file}")
        print(f"   Private Key: {key_file}")
        print("=" * 70)
        return str(cert_file), str(key_file)

    print("=" * 70)
    print("🔒 Generating Self-Signed SSL Certificate")
    print("=" * 70)
    print("\nThis certificate allows HTTPS access for camera permissions.")
    print("Browsers will show a security warning - this is normal for self-signed certs.")
    print("")

    try:
        # Try using OpenSSL command (most common)
        import subprocess

        cmd = [
            'openssl', 'req', '-x509', '-newkey', 'rsa:4096',
            '-nodes',  # No password
            '-keyout', str(key_file),
            '-out', str(cert_file),
            '-days', '365',
            '-subj', '/CN=localhost/O=Robot Mirror/C=US'
        ]

        print("Running: openssl req -x509 -newkey rsa:4096 ...")
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)

        if result.returncode == 0:
            print("\n" + "=" * 70)
            print("✅ SSL Certificate Generated Successfully!")
            print("=" * 70)
            print(f"\n📄 Certificate: {cert_file}")
            print(f"🔑 Private Key: {key_file}")
            print(f"📅 Valid for: 365 days")
            print("\n" + "=" * 70)
            print("⚠️  IMPORTANT: Browser Security Warning")
            print("=" * 70)
            print("\nWhen you first visit the site, you'll see:")
            print('  "Your connection is not private" or "Not Secure"')
            print("\nThis is normal for self-signed certificates.")
            print("\nTo proceed:")
            print("  • Chrome/Edge: Click 'Advanced' → 'Proceed to localhost (unsafe)'")
            print("  • Firefox: Click 'Advanced' → 'Accept the Risk and Continue'")
            print("  • Safari: Click 'Show Details' → 'visit this website'")
            print("\n" + "=" * 70)

            return str(cert_file), str(key_file)
        else:
            print(f"\n❌ OpenSSL failed: {result.stderr}")
            raise RuntimeError("OpenSSL command failed")

    except FileNotFoundError:
        print("\n❌ OpenSSL not found. Trying Python cryptography library...")

        try:
            # Fallback to Python cryptography library
            from cryptography import x509
            from cryptography.x509.oid import NameOID
            from cryptography.hazmat.primitives import hashes
            from cryptography.hazmat.primitives.asymmetric import rsa
            from cryptography.hazmat.primitives import serialization

            # Generate private key
            print("Generating RSA private key...")
            private_key = rsa.generate_private_key(
                public_exponent=65537,
                key_size=4096,
            )

            # Generate certificate
            print("Generating certificate...")
            subject = issuer = x509.Name([
                x509.NameAttribute(NameOID.COUNTRY_NAME, "US"),
                x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Robot Mirror"),
                x509.NameAttribute(NameOID.COMMON_NAME, "localhost"),
            ])

            cert = x509.CertificateBuilder().subject_name(
                subject
            ).issuer_name(
                issuer
            ).public_key(
                private_key.public_key()
            ).serial_number(
                x509.random_serial_number()
            ).not_valid_before(
                datetime.utcnow()
            ).not_valid_after(
                datetime.utcnow() + timedelta(days=365)
            ).add_extension(
                x509.SubjectAlternativeName([
                    x509.DNSName("localhost"),
                    x509.DNSName("127.0.0.1"),
                    x509.IPAddress(__import__('ipaddress').IPv4Address('127.0.0.1')),
                ]),
                critical=False,
            ).sign(private_key, hashes.SHA256())

            # Write private key
            with open(key_file, "wb") as f:
                f.write(private_key.private_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PrivateFormat.TraditionalOpenSSL,
                    encryption_algorithm=serialization.NoEncryption()
                ))

            # Write certificate
            with open(cert_file, "wb") as f:
                f.write(cert.public_bytes(serialization.Encoding.PEM))

            print("\n" + "=" * 70)
            print("✅ SSL Certificate Generated Successfully (Python cryptography)!")
            print("=" * 70)
            print(f"\n📄 Certificate: {cert_file}")
            print(f"🔑 Private Key: {key_file}")
            print(f"📅 Valid for: 365 days")
            print("\n⚠️  Browser will show security warning (normal for self-signed certs)")
            print("=" * 70)

            return str(cert_file), str(key_file)

        except ImportError:
            print("\n" + "=" * 70)
            print("❌ ERROR: Cannot generate SSL certificate")
            print("=" * 70)
            print("\nNeither OpenSSL nor Python cryptography library is available.")
            print("\nPlease install one of the following:")
            print("\n  Option 1 (Recommended): Install OpenSSL")
            print("    • Ubuntu/Debian: sudo apt-get install openssl")
            print("    • macOS: brew install openssl")
            print("    • Windows: Download from https://slproweb.com/products/Win32OpenSSL.html")
            print("\n  Option 2: Install Python cryptography")
            print("    pip install cryptography")
            print("\n" + "=" * 70)
            sys.exit(1)

    except Exception as error:
        print(f"\n❌ Error generating certificate: {error}")
        sys.exit(1)


def main():
    """Main entry point."""
    try:
        # Check if certificates already exist
        ssl_dir = Path(__file__).parent / 'ssl'
        cert_file = ssl_dir / 'cert.pem'
        key_file = ssl_dir / 'key.pem'

        if cert_file.exists() and key_file.exists():
            print("\n" + "=" * 70)
            print("✅ SSL Certificates already exist")
            print("=" * 70)
            print(f"\n📄 Certificate: {cert_file}")
            print(f"🔑 Private Key: {key_file}")
            print("\nTo regenerate, delete the ssl/ directory first:")
            print("   rm -rf ssl/")
            print("   python generate_ssl_cert.py")
            print("=" * 70 + "\n")
            return

        # Try mkcert first (locally-trusted, no browser warnings)
        if check_mkcert_installed():
            print("\n✅ mkcert found! Using locally-trusted certificates...")
            cert_file, key_file = generate_mkcert_certificate()

            if cert_file and key_file:
                print("\n✅ Setup complete! You can now run:")
                print("   make live-https")
                print("\n   Or:")
                print("   python live_server.py --https")
                print("\n✅ No browser security warnings on this computer!")
                print("📱 For mobile devices, install the CA certificate (see instructions above)")
                print("")
                return
            else:
                print("\n⚠️  mkcert failed, falling back to self-signed certificate...")

        else:
            print("\n" + "=" * 70)
            print("⚠️  mkcert not found")
            print("=" * 70)
            print("\nFor TRUSTED certificates (no browser warnings), install mkcert:")
            print("\n  macOS:")
            print("    brew install mkcert")
            print("    brew install nss  # For Firefox")
            print("\n  Linux:")
            print("    # Install certutil first (for Firefox support)")
            print("    sudo apt install libnss3-tools  # Debian/Ubuntu")
            print("    sudo yum install nss-tools       # Fedora/CentOS")
            print("    # Then install mkcert")
            print("    curl -JLO https://dl.filippo.io/mkcert/latest?for=linux/amd64")
            print("    chmod +x mkcert-v*-linux-amd64")
            print("    sudo mv mkcert-v*-linux-amd64 /usr/local/bin/mkcert")
            print("\n  Windows:")
            print("    choco install mkcert  # Using Chocolatey")
            print("    # Or download from: https://github.com/FiloSottile/mkcert/releases")
            print("\n" + "=" * 70)
            print("\nFalling back to self-signed certificate...")
            print("(Browser will show security warning)")
            print("=" * 70 + "\n")

        # Fallback to self-signed certificate
        cert_file, key_file = generate_self_signed_cert()
        print("\n✅ Setup complete! You can now run:")
        print("   make live-https")
        print("\n⚠️  Note: Browser will show security warning (self-signed cert)")
        print("💡 Tip: Install mkcert for trusted certificates without warnings")
        print("")

    except KeyboardInterrupt:
        print("\n\n⚠️  Cancelled by user")
        sys.exit(1)


if __name__ == '__main__':
    main()
