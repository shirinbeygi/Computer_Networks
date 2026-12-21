from pysimplesoap.client import SoapClient

# اتصال به وب سرویس
client = SoapClient(wsdl='http://127.0.0.1:8000/?wsdl', trace=False)

# سه نقطه نمونه (عرض، طول): تهران، کرج، قم
result = client.GetPerimeter(
    lat1=35.6892, lon1=51.3890,
    lat2=35.8400, lon2=50.9391,
    lat3=34.6399, lon3=50.8759
)

print("جواب کامل:", result)
print("محیط مثلث (متر):", result['perimeter'])
