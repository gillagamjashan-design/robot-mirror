#!/usr/bin/env python3
"""
Generate self-signed SSL certificate for HTTPS server.
This allows camera access from network devices (browsers require HTTPS for getUserMedia).
"""

import os
import sys
from datetime import datetime, timedelta
from pathlib import Path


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
        cert_file, key_file = generate_self_signed_cert()
        print("\n✅ Setup complete! You can now run:")
        print("   make live-https")
        print("\n   Or:")
        print("   python live_server.py --https")
        print("")
    except KeyboardInterrupt:
        print("\n\n⚠️  Cancelled by user")
        sys.exit(1)


if __name__ == '__main__':
    main()
