from django.db import models

# Class representing a geographic point
class GeoPoint():  
    
    # Initialize the point with its ID, latitude, and longitude
    def __init__(self, id, lat, lon):
        self.ID = id
        self.Lat = lat
        self.Lon = lon
