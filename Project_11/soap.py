
#  کتابخانه‌ها 
from pysimplesoap.server import SoapDispatcher, SOAPHandler
from http.server import HTTPServer
import math


#  Dispatcher 
dispatcher = SoapDispatcher(
    name='TriangleService',
    location='http://127.0.0.1:8000/',
    action='http://127.0.0.1:8000/',
    namespace='http://example.com/triangle.wsdl',
    trace=True,
    ns=True
)


#  تابع محاسبه فاصله بین دو نقطه 
# ورودی: عرض و طول دو نقطه (به درجه)
# خروجی: فاصله به متر
def distance(lat1, lon1, lat2, lon2):
    R = 6371000                      # شعاع زمین (متر)

    # تبدیل درجه به رادیان
    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    # اختلاف‌ها
    dlat = lat2 - lat1
    dlon = lon2 - lon1

    # فرمول هاورساین
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))

    return R * c


#  قدم 4: تابع اصلی (وب‌ متود) 
# محیط = ضلع1 + ضلع2 + ضلع3
def GetPerimeter(lat1, lon1, lat2, lon2, lat3, lon3):
    side1 = distance(lat1, lon1, lat2, lon2)   # از نقطه 1 تا 2
    side2 = distance(lat2, lon2, lat3, lon3)   # از نقطه 2 تا 3
    side3 = distance(lat3, lon3, lat1, lon1)   # از نقطه 3 تا 1
    return side1 + side2 + side3


#   ثبت تابع به عنوان وب‌متود 
dispatcher.register_function(
    name='GetPerimeter',
    fn=GetPerimeter,
    returns={'perimeter': float},
    args={'lat1': float, 'lon1': float,
          'lat2': float, 'lon2': float,
          'lat3': float, 'lon3': float}
)


#   مدیریت درخواست‌ها 
class SOAPRequestHandler(SOAPHandler):

    # وقتی کسی آدرس را در مرورگر باز کند 
    def do_GET(self):
        wsdl_xml = dispatcher.wsdl()
        self.send_response(200)
        self.send_header('Content-type', 'text/xml; charset=utf-8')
        self.send_header('Content-Length', len(wsdl_xml))
        self.end_headers()
        self.wfile.write(wsdl_xml)

    # وقتی کلاینت متود را صدا بزند
    def do_POST(self):
        data_bytes = self.rfile.read(int(self.headers['content-length']))
        data = data_bytes.decode('utf-8')
        response = dispatcher.dispatch(data)
        self.send_response(200)
        self.send_header('Content-type', 'text/xml; charset=utf-8')
        self.end_headers()
        self.wfile.write(response)


#  اجرای سرور 
if __name__ == '__main__':
    httpd = HTTPServer(('127.0.0.1', 8000), SOAPRequestHandler)
    print("Service is running on http://127.0.0.1:8000/")
    print("WSDL: http://127.0.0.1:8000/?wsdl")
    httpd.serve_forever()
