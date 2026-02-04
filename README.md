# 🌿 Green Route AI

**AI-Powered Route Planner with Real-Time Traffic Integration**

An intelligent route optimization system designed for delivery services in India, featuring real-time traffic awareness, fuel cost calculations, and multi-stop route planning. Built with 100% free APIs - no billing or credit card required!

[![Python](https://img.shields.io/badge/Python-3.13-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.0.0-green.svg)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

---

## 📋 Table of Contents

- [Features](#-features)
- [Demo](#-demo)
- [Tech Stack](#-tech-stack)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Usage](#-usage)
- [API Documentation](#-api-documentation)
- [Deployment](#-deployment)
- [Project Structure](#-project-structure)
- [Contributing](#-contributing)
- [License](#-license)
- [Contact](#-contact)

---

## ✨ Features

### 🗺️ Smart Routing
- **Real-Time Traffic Integration** - Color-coded routes based on traffic conditions (green/orange/red)
- **Alternative Routes** - Get up to 3 optimized route options
- **Multi-Stop Planning** - Optimize routes with multiple waypoints
- **Accurate GPS** - High-precision current location detection with validation

### ⛽ Fuel Optimization
- **Fuel Cost Calculator** - Precise fuel consumption estimates
- **Multiple Vehicle Types** - Support for bikes, cars, vans, trucks, autos
- **Fuel Type Selection** - Petrol, Diesel, CNG, Electric
- **CO2 Emissions** - Environmental impact tracking
- **Traffic-Aware Calculations** - Adjusts for congestion and road conditions

### 🇮🇳 India-Specific
- **Free APIs** - No Google Maps billing issues
- **India-Optimized** - Tailored for Indian roads and locations
- **Location Search** - Smart autocomplete for Indian addresses
- **Geocoding & Reverse Geocoding** - Convert between addresses and coordinates

### 🎨 User Experience
- **Interactive Maps** - Smooth Leaflet.js visualization
- **Responsive Design** - Works on mobile, tablet, and desktop
- **Real-Time Updates** - Live route rendering
- **Traffic Banners** - Visual traffic status indicators

---

## 🎥 Demo

### Live Demo
🚀 **[View Live Demo](https://greenrouteai.onrender.com)** *(Coming soon after deployment)*

---

## 🛠️ Tech Stack

### Backend
- **Flask 3.0.0** - Python web framework
- **Gunicorn** - Production WSGI server
- **Python 3.13** - Core language

### Frontend
- **Vanilla JavaScript** - No heavy frameworks
- **Leaflet.js** - Interactive map rendering
- **HTML5/CSS3** - Modern responsive design

### APIs (All Free!)
- **Nominatim** - Geocoding (OpenStreetMap)
- **Photon** - Fast location search
- **OSRM** - Route calculation
- **OpenRouteService** - Traffic-aware routing (2000 requests/day free)

### Deployment
- **Render** - Recommended (free forever)
- **Railway** - Alternative ($5 credit/month)
- **PythonAnywhere** - Another option

---

## 📦 Installation

### Prerequisites
- Python 3.13+ ([Download](https://www.python.org/downloads/))
- pip (comes with Python)
- Git ([Download](https://git-scm.com/downloads))

### Step 1: Clone Repository

```bash
git clone https://github.com/codewithmishu/GreenRouteAI.git
cd GreenRouteAI
```

### Step 2: Create Virtual Environment

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Set Up Environment Variables

```bash
cp .env.template .env
```

Edit `.env` and add your API keys:
```env
# OpenRouteService API Key (optional but recommended for traffic)
# Get free key at: https://openrouteservice.org/dev/#/signup
OPENROUTE_API_KEY=your_ors_api_key_here

# Flask Configuration
FLASK_ENV=development
SECRET_KEY=your-secret-key-change-this-in-production
```

### Step 5: Run Application

```bash
python app.py
```

Visit: **http://localhost:5000**

---

## ⚙️ Configuration

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENROUTE_API_KEY` | No | - | OpenRouteService API key for traffic features |
| `FLASK_ENV` | No | `production` | Flask environment (`development` or `production`) |
| `SECRET_KEY` | Yes | - | Flask secret key for sessions |
| `PORT` | No | `5000` | Port to run the application |

### Getting API Keys

#### OpenRouteService (Traffic Features)
1. Go to https://openrouteservice.org/dev/#/signup
2. Sign up for free account
3. Create a new API key
4. Add to `.env`: `OPENROUTE_API_KEY=your_key_here`
5. **Limits:** 2000 requests/day (free tier)

**Note:** Traffic features work without ORS API key using time-based estimation, but real-time traffic requires the API key.

---

## 🚀 Usage

### 1. Single Route Planning

1. Enter **pickup location** (or use "Use Current Location")
2. Enter **drop-off location**
3. Select **vehicle type** and **fuel type**
4. Toggle **"Use Traffic Data"** for real-time routing
5. Click **"Calculate Route"**

**Result:** 
- Optimized route with distance and time
- Fuel cost breakdown
- CO2 emissions
- Alternative routes (if available)
- Color-coded traffic visualization

### 2. Multi-Stop Route Planning

1. Go to **"Multi-Stop Route"** tab
2. Enter **origin** (starting point)
3. Add multiple **destinations** using "+ Add Destination"
4. Select vehicle and fuel preferences
5. Click **"Optimize Route"**

**Result:**
- Best order to visit all locations
- Total distance and time
- Cumulative fuel cost
- Individual leg breakdown

### 3. Understanding Traffic Colors

| Color | Traffic Level | Speed Impact |
|-------|---------------|--------------|
| 🟢 Green | Light | Minimal delay |
| 🟠 Orange | Moderate | 15-30% slower |
| 🔴 Red | Heavy | 40-60% slower |

---

## 📡 API Documentation

### Base URL
```
http://localhost:5000/api
```

### Endpoints

#### 1. Search Places
```http
GET /api/search?q=<query>&limit=<number>
```

**Parameters:**
- `q` (required): Search query (min 2 characters)
- `limit` (optional): Max results (default: 5, max: 10)

**Response:**
```json
{
  "success": true,
  "results": [
    {
      "name": "Connaught Place, New Delhi",
      "lat": 28.6304,
      "lon": 77.2177,
      "type": "neighbourhood"
    }
  ],
  "count": 1
}
```

#### 2. Geocode Address
```http
GET /api/geocode?address=<address>
```

**Parameters:**
- `address` (required): Address to convert to coordinates

**Response:**
```json
{
  "success": true,
  "result": {
    "lat": 28.6139,
    "lon": 77.2090,
    "display_name": "New Delhi, Delhi, India"
  }
}
```

#### 3. Calculate Route
```http
POST /api/route
```

**Request Body:**
```json
{
  "start": {
    "lat": 28.6139,
    "lon": 77.2090
  },
  "end": {
    "lat": 28.5355,
    "lon": 77.3910
  },
  "vehicle_type": "car",
  "fuel_type": "petrol",
  "use_traffic": true
}
```

**Response:**
```json
{
  "success": true,
  "route": {
    "distance": 25.3,
    "duration": 48,
    "coordinates": [[28.6139, 77.2090], ...],
    "traffic_status": "moderate",
    "alternatives": [...]
  },
  "fuel": {
    "fuel_required": 1.69,
    "fuel_cost": 176.11,
    "co2_emissions": 3.90,
    "efficiency_rating": "B"
  }
}
```

#### 4. Multi-Stop Route
```http
POST /api/multi-route
```

**Request Body:**
```json
{
  "origin": {"lat": 28.6139, "lon": 77.2090},
  "destinations": [
    {"lat": 28.5355, "lon": 77.3910},
    {"lat": 28.7041, "lon": 77.1025}
  ],
  "vehicle_type": "car",
  "fuel_type": "petrol"
}
```

**Response:**
```json
{
  "success": true,
  "optimized_route": {
    "total_distance": 52.4,
    "total_duration": 95,
    "order": [0, 1],
    "legs": [...]
  },
  "fuel": {
    "total_fuel_required": 3.49,
    "total_fuel_cost": 364.14
  }
}
```

---

## 🌐 Deployment

### Quick Deploy on Render (Recommended - Free Forever)

1. **Create GitHub Repository**
   ```bash
   git add .
   git commit -m "Initial commit"
   git push origin main
   ```

2. **Deploy on Render**
   - Go to [render.com](https://render.com)
   - Sign up with GitHub
   - Click **"New Web Service"**
   - Select **GreenRouteAI** repository
   - Configure:
     - **Name:** greenrouteai
     - **Region:** Singapore (fastest for India)
     - **Branch:** main
     - **Build Command:** `pip install -r requirements.txt`
     - **Start Command:** `gunicorn app:app`
   - Add environment variables:
     - `OPENROUTE_API_KEY`
     - `SECRET_KEY`
   - Click **"Create Web Service"**

3. **Live in 2-3 minutes!**
   - URL: `https://greenrouteai.onrender.com`

**Render Benefits:**
- ✅ 100% free forever
- ✅ Auto-deploy on git push
- ✅ HTTPS included
- ✅ No credit card needed
- ⚠️ Sleeps after 15 min inactivity (30s wake time)

📚 **Detailed Guide:** See [DEPLOYMENT.md](DEPLOYMENT.md) for step-by-step instructions.

---

## 📁 Project Structure

```
GreenRouteAI/
├── app.py                      # Main Flask application
├── config.py                   # Configuration settings
├── requirements.txt            # Python dependencies
├── Procfile                    # Deployment configuration
├── runtime.txt                 # Python version specification
├── .env.template               # Environment variables template
├── .gitignore                  # Git ignore rules
│
├── algorithms/                 # Routing algorithms
│   ├── __init__.py
│   ├── astar.py               # A* pathfinding
│   ├── dijkstra.py            # Dijkstra's algorithm
│   └── optimizer.py           # Route optimization
│
├── services/                   # Business logic layer
│   ├── __init__.py
│   ├── india_location_service.py   # Location APIs wrapper
│   ├── fuel_calculator.py          # Fuel calculations
│   └── routing_service.py          # Routing logic
│
├── static/                     # Frontend assets
│   ├── css/
│   │   └── style.css          # Main stylesheet
│   ├── js/
│   │   ├── app.js             # Main application logic
│   │   └── map.js             # Map handler (Leaflet)
│   └── images/
│       └── favicon.svg        # Site icon
│
├── templates/                  # HTML templates
│   ├── index.html             # Home page
│   └── about.html             # About page
│
└── docs/                       # Documentation
    ├── DEPLOYMENT.md          # Deployment guide
    ├── TRAFFIC_SETUP.md       # Traffic features setup
    └── DEPLOY_CHECKLIST.txt   # Quick deployment checklist
```

---

## 🎯 Key Components Explained

### Backend Services

#### `IndiaLocationService` (services/india_location_service.py)
Handles all location-related operations using free APIs:
- **Nominatim**: Primary geocoding service
- **Photon**: Fast location search with autocomplete
- **OSRM**: Route calculation
- **OpenRouteService**: Traffic-aware routing

**Key Methods:**
```python
search_places(query, limit)      # Search for locations
geocode(address)                 # Address → coordinates
reverse_geocode(lat, lon)        # Coordinates → address
get_route_with_traffic(start, end, profile)  # Traffic-aware routing
get_traffic_info(coordinates)    # Traffic status estimation
```

#### `FuelCalculator` (services/fuel_calculator.py)
Calculates fuel consumption and costs:
- Supports multiple vehicle types
- Handles different fuel types
- Adjusts for traffic and road conditions
- Calculates CO2 emissions

**Key Methods:**
```python
calculate(distance, vehicle_type, fuel_type, mileage, traffic_factor, road_condition)
calculate_multi_stop(legs, vehicle_type, fuel_type, mileage)
```

### Frontend Components

#### `MapHandler` (static/js/map.js)
Leaflet.js wrapper for map interactions:
- Marker management (pickup, dropoff, waypoints)
- Route rendering with traffic colors
- Bounds fitting and zoom control
- Custom popup creation

**Key Methods:**
```javascript
addMarker(lat, lon, options)            // Add custom marker
drawRoute(coordinates, options)         // Draw route line
drawTrafficAwareRoute(coords, traffic)  // Color-coded route
fitBounds()                             // Auto-zoom to show all markers
clearAll()                              // Reset map
```

#### `app.js` (static/js/app.js)
Main application logic:
- Form handling and validation
- API communication
- Autocomplete for location search
- Result display and formatting
- GPS location detection

---

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

### 1. Fork the Repository
```bash
git clone https://github.com/codewithmishu/GreenRouteAI.git
cd GreenRouteAI
```

### 2. Create a Branch
```bash
git checkout -b feature/your-feature-name
```

### 3. Make Changes
- Follow existing code style
- Add comments to explain complex logic
- Update documentation if needed

### 4. Test Your Changes
```bash
python app.py
# Test in browser
```

### 5. Commit and Push
```bash
git add .
git commit -m "Add: your feature description"
git push origin feature/your-feature-name
```

### 6. Create Pull Request
- Go to GitHub repository
- Click "New Pull Request"
- Describe your changes
- Submit for review

---

## 🐛 Known Issues

1. **Free Tier Limitations**
   - OpenRouteService: 2000 requests/day
   - Render free tier sleeps after 15 min inactivity
   - OSRM may be slower during peak hours

2. **GPS Accuracy**
   - Browser-based GPS can be 50-100m off in urban areas
   - Requires HTTPS for location access (works on localhost)

3. **Traffic Data**
   - Real-time traffic requires OpenRouteService API key
   - Falls back to time-based estimation without key

---

## 📝 License

This project is licensed under the **MIT License**.

```
MIT License

Copyright (c) 2026 codewithmishu

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

## 📧 Contact

**Developer:** codewithmishu

- GitHub: [@codewithmishu](https://github.com/codewithmishu)
- Project: [GreenRouteAI](https://github.com/codewithmishu/GreenRouteAI)
- Issues: [Report Bug](https://github.com/codewithmishu/GreenRouteAI/issues)

---

## 🙏 Acknowledgments

- **OpenStreetMap** - Map data and geocoding
- **Leaflet.js** - Interactive map library
- **Flask** - Python web framework
- **Nominatim** - Free geocoding service
- **OSRM** - Open-source routing engine
- **OpenRouteService** - Traffic-aware routing

---

## 📊 Project Status

- ✅ **Core Features:** Complete
- ✅ **Traffic Integration:** Complete
- ✅ **Multi-Stop Routing:** Complete
- ✅ **Deployment Ready:** Yes
- 🚧 **Mobile App:** Planned
- 🚧 **API v2:** In development

---

## ⭐ Star History

If you find this project helpful, please give it a ⭐ on GitHub!

---

## 🚀 What's Next?

- [ ] Real-time traffic updates via WebSockets
- [ ] Offline route caching
- [ ] PWA support for mobile
- [ ] Driver analytics dashboard
- [ ] Integration with Google Calendar
- [ ] Voice-guided navigation
- [ ] Multi-language support (Hindi, Tamil, etc.)

---

<div align="center">

**Made with ❤️ in India**

[Report Bug](https://github.com/codewithmishu/GreenRouteAI/issues) · [Request Feature](https://github.com/codewithmishu/GreenRouteAI/issues) · [Documentation](DEPLOYMENT.md)

</div>
