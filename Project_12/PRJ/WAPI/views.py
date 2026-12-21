from django.shortcuts import render
import math
from django.http import JsonResponse
from WAPI.models import GeoPoint

# Mean radius of the Earth in meters
R = 6371008.8



# Calculate the distance between two geographic points
def haversine(p1, p2):
    
    # Convert latitude and longitude from degrees to radians
    la1, lo1 = math.radians(p1.Lat), math.radians(p1.Lon)
    la2, lo2 = math.radians(p2.Lat), math.radians(p2.Lon)
    
    # Calculate the Haversine formula
    a = (math.sin((la2 - la1) / 2) ** 2
        + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2)
    
    # Return the distance in meters
    return 2 * R * math.asin(math.sqrt(a))



# Calculate the perimeter of a triangle using three geographic points
def GetPerimeter(request, lat1, lon1, lat2, lon2, lat3, lon3):
    
    # Create three geographic points
    pts = [
        GeoPoint(1, lat1, lon1),
        GeoPoint(2, lat2, lon2),
        GeoPoint(3, lat3, lon3)
    ]

    # Validate latitude and longitude values
    for p in pts:
        if not (-90 <= p.Lat <= 90 and -180 <= p.Lon <= 180):
            return JsonResponse(
                {'error': 'Invalid WGS84 coordinates'},
                status=400
            )
    # Calculate the three sides of the triangle
    a = haversine(pts[0], pts[1])
    b = haversine(pts[1], pts[2])
    c = haversine(pts[2], pts[0])
    
    # Calculate and prepare the results
    data = {
        'side_12_m': round(a, 2),
        'side_23_m': round(b, 2),
        'side_31_m': round(c, 2),
        'perimeter_m': round(a + b + c, 2),
        'perimeter_km': round((a + b + c) / 1000, 3),
    }
    # Return the results as JSON
    return JsonResponse(data)


