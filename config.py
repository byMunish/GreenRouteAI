"""
Green Route AI - Configuration Settings
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Application configuration"""
    
    # Flask settings
    SECRET_KEY = os.getenv('SECRET_KEY', 'greenrouteai-secret-key-2024')
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
    
    # Google Maps API Configuration
    GOOGLE_MAPS_API_KEY = os.getenv('GOOGLE_MAPS_API_KEY', 'YOUR_GOOGLE_MAPS_API_KEY_HERE')
    
    # Google Maps API URLs
    GOOGLE_GEOCODING_URL = 'https://maps.googleapis.com/maps/api/geocode/json'
    GOOGLE_DIRECTIONS_URL = 'https://maps.googleapis.com/maps/api/directions/json'
    GOOGLE_PLACES_URL = 'https://maps.googleapis.com/maps/api/place'
    
    # Default vehicle settings
    DEFAULT_MILEAGE = 15  # km per liter
    DEFAULT_FUEL_PRICE = 100  # INR per liter
    DEFAULT_SPEED = 40  # km/h average speed
    
    # Fuel types and prices (INR)
    FUEL_PRICES = {
        'petrol': 104.21,
        'diesel': 90.76,
        'cng': 76.59,
        'electric': 8.0  # per kWh equivalent
    }
    
    # Vehicle efficiency factors
    VEHICLE_EFFICIENCY = {
        'bike': {'base_mileage': 45, 'traffic_factor': 0.85},
        'scooter': {'base_mileage': 50, 'traffic_factor': 0.88},
        'car': {'base_mileage': 15, 'traffic_factor': 0.75},
        'van': {'base_mileage': 10, 'traffic_factor': 0.70},
        'truck': {'base_mileage': 6, 'traffic_factor': 0.65}
    }
    
    # CO2 emissions (kg per liter)
    CO2_EMISSIONS = {
        'petrol': 2.31,
        'diesel': 2.68,
        'cng': 1.93,
        'electric': 0.5  # per kWh equivalent
    }


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
