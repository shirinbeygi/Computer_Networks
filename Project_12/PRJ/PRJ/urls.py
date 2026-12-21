from django.contrib import admin
from django.urls import path, register_converter
import WAPI.views


# Convert URL parameters into floating-point numbers
class FloatConverter:
    regex = r'-?\d+(\.\d+)?'
    
    def to_python(self, value):
        return float(value)

    def to_url(self, value):
        return str(value)


# Register the custom float converter
register_converter(FloatConverter, 'float')

urlpatterns = [
    path('admin/', admin.site.urls),

    # Define the API URL for calculating the triangle perimeter
    path(
        'GetPerimeter/<float:lat1>/<float:lon1>/<float:lat2>/<float:lon2>/<float:lat3>/<float:lon3>/',
        WAPI.views.GetPerimeter,
        name='GetPerimeter'
    ),
]