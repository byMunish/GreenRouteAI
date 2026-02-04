#!/usr/bin/env python3
"""
Test script to debug the routing issue
"""
import sys
sys.path.append('/home/codewithmishu/GreenRouteAI')

from services.routing_service import RoutingService

def test_route():
    print("Testing route calculation...")
    
    routing_service = RoutingService()
    
    # Test simple route
    try:
        print("Testing Delhi to Mumbai route...")
        result = routing_service.calculate_route(
            pickup="Delhi, India",
            dropoff="Mumbai, India", 
            vehicle_type="bike",
            fuel_type="petrol",
            mileage=45
        )
        
        print(f"Result: {result}")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_route()