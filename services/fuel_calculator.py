"""
Green Route AI - Fuel Calculator Service
Calculates fuel consumption, costs, and environmental impact.
"""
from typing import Dict, Optional
from config import Config


class FuelCalculator:
    """
    Comprehensive fuel calculator for delivery vehicles.
    
    Features:
    - Multiple fuel type support
    - Vehicle-specific calculations
    - Traffic and road condition adjustments
    - CO2 emission calculations
    - Cost estimation in INR
    """
    
    def __init__(self):
        self.config = Config()
        
        # Fuel prices (INR per liter/kWh)
        self.fuel_prices = {
            'petrol': 104.21,
            'diesel': 90.76,
            'cng': 76.59,
            'electric': 8.0  # per kWh
        }
        
        # Vehicle base mileage (km per liter)
        self.vehicle_mileage = {
            'bike': 45,
            'scooter': 50,
            'car': 15,
            'van': 10,
            'truck': 6,
            'auto': 25
        }
        
        # CO2 emissions (kg per liter)
        self.co2_emissions = {
            'petrol': 2.31,
            'diesel': 2.68,
            'cng': 1.93,
            'electric': 0.5  # per kWh (grid average)
        }
        
        # Energy consumption for electric vehicles (kWh per km)
        self.ev_consumption = {
            'bike': 0.02,
            'scooter': 0.025,
            'car': 0.15,
            'van': 0.25,
            'truck': 0.4
        }
    
    def calculate(self, distance: float, vehicle_type: str = 'car',
                  fuel_type: str = 'petrol', mileage: float = None,
                  traffic_factor: float = 1.0, 
                  road_condition: str = 'average') -> Dict:
        """
        Calculate comprehensive fuel metrics.
        
        Args:
            distance: Distance in kilometers
            vehicle_type: Type of vehicle
            fuel_type: Type of fuel used
            mileage: Custom mileage (km/l), uses default if not provided
            traffic_factor: Traffic multiplier (1.0 = normal, 1.5 = heavy)
            road_condition: 'good', 'average', or 'poor'
        
        Returns:
            {
                'fuel_required': 2.5,
                'fuel_cost': 260.50,
                'co2_emissions': 5.78,
                'efficiency_rating': 'B',
                'savings_tips': [...]
            }
        """
        # Get base mileage
        if mileage is None:
            mileage = self.vehicle_mileage.get(vehicle_type, 15)
        
        # Road condition adjustments
        condition_factors = {
            'good': 1.0,
            'average': 1.1,
            'poor': 1.25
        }
        condition_factor = condition_factors.get(road_condition, 1.1)
        
        # Calculate effective mileage
        effective_mileage = mileage / (traffic_factor * condition_factor)
        
        # Calculate fuel required
        if fuel_type == 'electric':
            # Electric vehicles: calculate in kWh
            consumption = self.ev_consumption.get(vehicle_type, 0.15)
            # Adjust for conditions
            adjusted_consumption = consumption * traffic_factor * condition_factor
            fuel_required = distance * adjusted_consumption
            unit = 'kWh'
        else:
            # ICE vehicles: calculate in liters
            fuel_required = distance / effective_mileage
            unit = 'liters'
        
        # Calculate cost
        fuel_price = self.fuel_prices.get(fuel_type, 100)
        fuel_cost = fuel_required * fuel_price
        
        # Calculate CO2 emissions
        co2_per_unit = self.co2_emissions.get(fuel_type, 2.31)
        co2_emissions = fuel_required * co2_per_unit
        
        # Calculate efficiency rating
        efficiency_rating = self._calculate_efficiency_rating(
            distance, fuel_required, vehicle_type, fuel_type
        )
        
        # Generate savings tips
        savings_tips = self._generate_savings_tips(
            vehicle_type, fuel_type, traffic_factor, road_condition
        )
        
        # Calculate comparison with alternatives
        alternatives = self._calculate_alternatives(
            distance, vehicle_type, traffic_factor, road_condition
        )
        
        return {
            'fuel_required': round(fuel_required, 2),
            'fuel_unit': unit,
            'fuel_cost': round(fuel_cost, 2),
            'fuel_cost_formatted': f"₹{fuel_cost:,.2f}",
            'co2_emissions': round(co2_emissions, 2),
            'co2_unit': 'kg',
            'effective_mileage': round(effective_mileage, 2),
            'efficiency_rating': efficiency_rating,
            'savings_tips': savings_tips,
            'alternatives': alternatives,
            'details': {
                'distance_km': distance,
                'vehicle_type': vehicle_type,
                'fuel_type': fuel_type,
                'base_mileage': mileage,
                'traffic_factor': traffic_factor,
                'road_condition': road_condition,
                'fuel_price_per_unit': fuel_price
            }
        }
    
    def _calculate_base(self, distance: float, vehicle_type: str = 'car',
                       fuel_type: str = 'petrol', mileage: float = None,
                       traffic_factor: float = 1.0, 
                       road_condition: str = 'average') -> Dict:
        """
        Calculate basic fuel metrics without alternatives to avoid recursion.
        """
        # Get base mileage
        if mileage is None:
            mileage = self.vehicle_mileage.get(vehicle_type, 15)
        
        # Road condition adjustments
        condition_factors = {
            'good': 1.0,
            'average': 1.1,
            'poor': 1.25
        }
        condition_factor = condition_factors.get(road_condition, 1.1)
        
        # Calculate effective mileage
        effective_mileage = mileage / (traffic_factor * condition_factor)
        
        # Calculate fuel required
        if fuel_type == 'electric':
            # Electric vehicles: calculate in kWh
            consumption = self.ev_consumption.get(vehicle_type, 0.15)
            adjusted_consumption = consumption * traffic_factor * condition_factor
            fuel_required = distance * adjusted_consumption
            unit = 'kWh'
        else:
            # ICE vehicles: calculate in liters
            fuel_required = distance / effective_mileage
            unit = 'liters'
        
        # Calculate cost
        fuel_price = self.fuel_prices.get(fuel_type, 100)
        fuel_cost = fuel_required * fuel_price
        
        # Calculate CO2 emissions
        co2_per_unit = self.co2_emissions.get(fuel_type, 2.31)
        co2_emissions = fuel_required * co2_per_unit
        
        return {
            'fuel_required': round(fuel_required, 2),
            'fuel_unit': unit,
            'fuel_cost': round(fuel_cost, 2),
            'fuel_cost_formatted': f"₹{fuel_cost:,.2f}",
            'co2_emissions': round(co2_emissions, 2),
            'co2_unit': 'kg',
            'effective_mileage': round(effective_mileage, 2)
        }
    
    def estimate_delivery_cost(self, distance: float, 
                               vehicle_type: str = 'bike',
                               fuel_type: str = 'petrol',
                               include_driver: bool = True) -> Dict:
        """
        Estimate total delivery cost including various factors.
        
        Returns:
            {
                'fuel_cost': 50,
                'driver_cost': 100,
                'maintenance_cost': 20,
                'total_cost': 170,
                'cost_per_km': 8.5
            }
        """
        # Get fuel cost
        fuel_data = self.calculate(distance, vehicle_type, fuel_type)
        fuel_cost = fuel_data['fuel_cost']
        
        # Driver cost (per km rates in India)
        driver_rates = {
            'bike': 5,
            'scooter': 5,
            'car': 12,
            'van': 15,
            'truck': 18,
            'auto': 8
        }
        driver_rate = driver_rates.get(vehicle_type, 10)
        driver_cost = distance * driver_rate if include_driver else 0
        
        # Maintenance cost (per km)
        maintenance_rates = {
            'bike': 0.5,
            'scooter': 0.5,
            'car': 2,
            'van': 3,
            'truck': 5,
            'auto': 1
        }
        maintenance_rate = maintenance_rates.get(vehicle_type, 1)
        maintenance_cost = distance * maintenance_rate
        
        # Total cost
        total_cost = fuel_cost + driver_cost + maintenance_cost
        cost_per_km = total_cost / distance if distance > 0 else 0
        
        return {
            'fuel_cost': round(fuel_cost, 2),
            'driver_cost': round(driver_cost, 2),
            'maintenance_cost': round(maintenance_cost, 2),
            'total_cost': round(total_cost, 2),
            'total_cost_formatted': f"₹{total_cost:,.2f}",
            'cost_per_km': round(cost_per_km, 2),
            'breakdown': {
                'fuel_percentage': round((fuel_cost / total_cost) * 100, 1) if total_cost > 0 else 0,
                'driver_percentage': round((driver_cost / total_cost) * 100, 1) if total_cost > 0 else 0,
                'maintenance_percentage': round((maintenance_cost / total_cost) * 100, 1) if total_cost > 0 else 0
            }
        }
    
    def _calculate_efficiency_rating(self, distance: float, fuel: float,
                                     vehicle_type: str, fuel_type: str) -> str:
        """Calculate efficiency rating (A to F)"""
        if fuel == 0 or distance == 0:
            return 'N/A'
        
        # Calculate actual efficiency
        actual_efficiency = distance / fuel
        
        # Get expected efficiency
        if fuel_type == 'electric':
            expected = 1 / self.ev_consumption.get(vehicle_type, 0.15)
        else:
            expected = self.vehicle_mileage.get(vehicle_type, 15)
        
        # Calculate ratio
        ratio = actual_efficiency / expected if expected > 0 else 0
        
        # Assign rating
        if ratio >= 1.0:
            return 'A'
        elif ratio >= 0.9:
            return 'B'
        elif ratio >= 0.8:
            return 'C'
        elif ratio >= 0.7:
            return 'D'
        elif ratio >= 0.6:
            return 'E'
        else:
            return 'F'
    
    def _generate_savings_tips(self, vehicle_type: str, fuel_type: str,
                               traffic_factor: float, road_condition: str) -> list:
        """Generate contextual savings tips"""
        tips = []
        
        if traffic_factor > 1.2:
            tips.append("🕐 Consider traveling during off-peak hours to avoid traffic")
        
        if road_condition == 'poor':
            tips.append("🛣️ Use main roads when possible for better fuel efficiency")
        
        if fuel_type == 'petrol' and vehicle_type in ['car', 'van', 'truck']:
            tips.append("⛽ Consider switching to CNG for 25% cost savings")
        
        if vehicle_type in ['bike', 'scooter']:
            tips.append("🔧 Regular maintenance can improve mileage by 10-15%")
        
        if fuel_type != 'electric':
            tips.append("🌱 Electric vehicles can reduce operating costs by up to 70%")
        
        tips.append("📦 Optimize route to combine multiple deliveries")
        
        return tips[:4]  # Return top 4 tips
    
    def _calculate_alternatives(self, distance: float, vehicle_type: str,
                               traffic_factor: float, road_condition: str) -> list:
        """Calculate cost for alternative fuel types"""
        alternatives = []
        
        fuel_types = ['petrol', 'diesel', 'cng', 'electric']
        
        for fuel in fuel_types:
            # Use _calculate_base to avoid recursion
            result = self._calculate_base(
                distance, vehicle_type, fuel, None,
                traffic_factor, road_condition
            )
            alternatives.append({
                'fuel_type': fuel,
                'cost': result['fuel_cost'],
                'co2': result['co2_emissions']
            })
        
        # Sort by cost
        alternatives.sort(key=lambda x: x['cost'])
        
        return alternatives
    
    def get_fuel_prices(self) -> Dict:
        """Get current fuel prices"""
        return {
            fuel: {
                'price': price,
                'unit': 'kWh' if fuel == 'electric' else 'liter',
                'formatted': f"₹{price}/{'kWh' if fuel == 'electric' else 'L'}"
            }
            for fuel, price in self.fuel_prices.items()
        }
    
    def update_fuel_price(self, fuel_type: str, new_price: float):
        """Update fuel price"""
        if fuel_type in self.fuel_prices:
            self.fuel_prices[fuel_type] = new_price


# Example usage
if __name__ == "__main__":
    calculator = FuelCalculator()
    
    # Calculate for a delivery
    result = calculator.calculate(
        distance=25,
        vehicle_type='bike',
        fuel_type='petrol',
        traffic_factor=1.2,
        road_condition='average'
    )
    
    print("Fuel Calculation Results:")
    print(f"  Fuel Required: {result['fuel_required']} {result['fuel_unit']}")
    print(f"  Cost: {result['fuel_cost_formatted']}")
    print(f"  CO2 Emissions: {result['co2_emissions']} kg")
    print(f"  Efficiency Rating: {result['efficiency_rating']}")
    print(f"\nSavings Tips:")
    for tip in result['savings_tips']:
        print(f"  {tip}")
    
    # Delivery cost estimation
    delivery = calculator.estimate_delivery_cost(25, 'bike', 'petrol')
    print(f"\nTotal Delivery Cost: {delivery['total_cost_formatted']}")
