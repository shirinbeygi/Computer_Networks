from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render

from WAPI.auth_service import AuthService
from WAPI.database import Database, DatabaseError
from WAPI.security import PasswordHasher
from WAPI.user_repository import UserRepository
from WAPI.validators import LoginValidator, ValidationError


def _create_service():
    # put the pieces together: database -> repository -> service
    database = Database(settings.LOGIN_DB_PATH)
    return AuthService(UserRepository(database), PasswordHasher())


def LoginPage(request):
    # the simple login form (with client-side validation)
    return render(request, 'WAPI/login.html')


def Login(request, username, password):
    # 1) check the input first
    try:
        username, password = LoginValidator.validate(username, password)
    except ValidationError as err:
        return JsonResponse({'Success': False, 'Message': str(err)}, status=400)

    # 2) ask the database
    try:
        user = _create_service().login(username, password)
    except DatabaseError:
        return JsonResponse({'Success': False, 'Message': 'Server error'}, status=500)

    # 3) wrong username or password
    if user is None:
        return JsonResponse({'Success': False, 'Message': 'Invalid username or password'})

    return JsonResponse({'Success': True, 'Message': 'Login successful',
                         'ID': user.ID, 'Username': user.Username})
