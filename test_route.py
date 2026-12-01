#!/usr/bin/env python3
"""
Smoke test for Green Route AI active services and Flask app.
"""
from services.fuel_calculator import FuelCalculator
from services.india_location_service import IndiaLocationService


def test_smoke():
    fuel = FuelCalculator()
    result = fuel.calculate(distance=45, vehicle_type="bike", fuel_type="petrol", mileage=45)
    assert result["fuel_required"] > 0
    assert result["fuel_cost"] > 0
    assert result["fuel_unit"] == "liters"

    loc = IndiaLocationService()
    traffic = loc.get_traffic_info([])
    assert "status" in traffic and "level" in traffic

    print("Smoke checks passed.")


if __name__ == "__main__":
    test_smoke()
