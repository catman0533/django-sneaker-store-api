from django.contrib.auth import authenticate, login, logout, get_user_model
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

# Импортируем вашу функцию слияния
from basket.services import merge_guest_basket_to_user

User = get_user_model()

class SignInView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        data = request.data
        username = data.get("username")
        password = data.get("password")

        if not username or not password:
            return Response(
                {"error": "username and password are required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        user = authenticate(request, username=username, password=password)

        if user is None:
            return Response(
                {"error": "invalid credentials"},
                status=status.HTTP_401_UNAUTHORIZED
            )

        # 1. Выполняем вход
        login(request, user)

        # 2. Сливаем гостевую корзину с корзиной пользователя
        #session_key = request.session.session_key
        #if session_key:
            #merge_guest_basket_to_user(user, session_key)

        #Вместо ключа строки провераяем саму сессия и передаем ее целиком
        if request.session:
            merge_guest_basket_to_user(user, request.session)

        return Response(
            {"message": "successful operation"},
            status=status.HTTP_200_OK
        )


class SignUpView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        name = request.data.get("name")
        username = request.data.get("username")
        password = request.data.get("password")

        if not name or not username or not password:
            return Response(
                {"error": "name, username and password are required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if User.objects.filter(username=username).exists():
            return Response(
                {"error": "user already exists"},
                status=status.HTTP_409_CONFLICT
            )

        user = User.objects.create_user(
            username=username,
            password=password,
            first_name=name
        )

        # 1. Автоматически логиним пользователя после регистрации
        login(request, user)

        # 2. Сливаем гостевую корзину (которая была у него до регистрации)
        session_key = request.session.session_key
        if session_key:
            merge_guest_basket_to_user(user, session_key)

        return Response(
            {"message": "successful operation"},
            status=status.HTTP_201_CREATED
        )


class SignOutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        logout(request)
        return Response(
            {"message": "successful operation"},
            status=status.HTTP_200_OK
        )