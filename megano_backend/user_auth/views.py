import json

from django.contrib.auth import authenticate, login, logout, get_user_model
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

# ВНИМАНИЕ: Замените 'your_app.utils' на реальный путь до вашей функции слияния корзины
from basket.services import merge_guest_basket_to_user

User = get_user_model()


def parse_frontend_data(request):
    """
    Хелпер для обхода бага фронтенда Megano, который отправляет JSON
    в виде строки, которая становится ключом словаря с пустым значением.
    """
    try:
        # Пробуем распарсить сырое тело запроса (работает в большинстве случаев)
        return json.loads(request.body)
    except Exception:
        # Резервный вариант, если Django распарсил данные как QueryDict
        try:
            return json.loads(list(request.data.keys())[0])
        except (IndexError, AttributeError, ValueError):
            return request.data


class SignUpView(APIView):
    def post(self, request):
        data = parse_frontend_data(request)

        name = data.get('name', '')
        username = data.get('username')
        password = data.get('password')

        if not username or not password:
            return Response(status=status.HTTP_400_BAD_REQUEST)

        # Проверка на существование пользователя (возвращает 409 Conflict)
        if User.objects.filter(username=username).exists():
            return Response(status=status.HTTP_409_CONFLICT)

        # Создание пользователя
        user = User.objects.create_user(username=username, password=password, first_name=name)

        # Авторизация
        login(request, user)

        # Слияние корзины гостя с корзиной пользователя
        if request.session:
            merge_guest_basket_to_user(user, request.session)

        return Response({"message": "successful operation"}, status=status.HTTP_201_CREATED)


class SignInView(APIView):
    def post(self, request):
        data = parse_frontend_data(request)

        username = data.get('username')
        password = data.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)

            # Слияние корзины при входе
            if request.session:
                merge_guest_basket_to_user(user, request.session)

            return Response({"message": "successful operation"}, status=status.HTTP_200_OK)

        return Response({"message": "invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)


class SignOutView(APIView):
    def post(self, request):
        logout(request)
        return Response({"message": "successful operation"}, status=status.HTTP_200_OK)
