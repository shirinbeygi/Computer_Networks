from django.contrib import admin
from django.urls import path
import WAPI.views

urlpatterns = [
    path('admin/', admin.site.urls),
    # login page in the browser
    path('', WAPI.views.LoginPage, name='LoginPage'),
    # the Web API itself, e.g. /Login/admin/1234/
    path('Login/<str:username>/<str:password>/', WAPI.views.Login, name='Login'),
]
