#!/usr/bin/env python3
"""
Google Maps API Setup Script for Green Route AI
"""

import os
import sys

def main():
    print("🗺️  Google Maps API Setup for Green Route AI")
    print("=" * 50)
    
    print("\n📋 Steps to get Google Maps API Key:")
    print("1. Go to https://console.cloud.google.com/")
    print("2. Create a new project or select existing project")
    print("3. Enable these APIs:")
    print("   - Maps JavaScript API")
    print("   - Geocoding API") 
    print("   - Directions API")
    print("   - Places API")
    print("4. Go to 'Credentials' and create an API Key")
    print("5. Restrict the API key (optional but recommended):")
    print("   - HTTP referrers: localhost:*")
    print("   - IP addresses: your server IP")
    
    print("\n🔑 Enter your Google Maps API Key:")
    api_key = input("API Key: ").strip()
    
    if not api_key:
        print("❌ No API key provided. Exiting.")
        sys.exit(1)
    
    # Check if .env file exists
    env_file = '.env'
    env_content = f"GOOGLE_MAPS_API_KEY={api_key}\n"
    
    if os.path.exists(env_file):
        print(f"\n📄 .env file exists. Updating API key...")
        
        with open(env_file, 'r') as f:
            lines = f.readlines()
        
        # Replace existing API key or add new one
        updated = False
        for i, line in enumerate(lines):
            if line.startswith('GOOGLE_MAPS_API_KEY='):
                lines[i] = f"GOOGLE_MAPS_API_KEY={api_key}\n"
                updated = True
                break
        
        if not updated:
            lines.append(f"GOOGLE_MAPS_API_KEY={api_key}\n")
        
        with open(env_file, 'w') as f:
            f.writelines(lines)
    else:
        print(f"\n📄 Creating new .env file...")
        with open(env_file, 'w') as f:
            f.write(env_content)
    
    print(f"✅ Google Maps API key saved to {env_file}")
    
    # Test API key
    print("\n🧪 Testing API key...")
    try:
        import requests
        test_url = f"https://maps.googleapis.com/maps/api/geocode/json?address=Delhi,India&key={api_key}"
        response = requests.get(test_url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data['status'] == 'OK':
                print("✅ API key is working correctly!")
                print(f"📍 Test result: {data['results'][0]['formatted_address']}")
            else:
                print(f"❌ API error: {data['status']}")
                if 'error_message' in data:
                    print(f"   Error message: {data['error_message']}")
        else:
            print(f"❌ HTTP error: {response.status_code}")
    except Exception as e:
        print(f"⚠️  Could not test API key: {e}")
    
    print("\n🚀 Setup complete! You can now run the application:")
    print("   python app.py")
    print("\n💡 Note: Restart the server if it's already running.")

if __name__ == "__main__":
    main()