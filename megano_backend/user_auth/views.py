from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
import json

# sign in
import json

from django.contrib.auth import authenticate, login
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import get_user_model


class SignInView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
        except json.JSONDecodeError:
            return Response(
                {"error": "invalid json"},
                status=status.HTTP_400_BAD_REQUEST
            )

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

        login(request, user)

        return Response(
            {"message": "successful operation"},
            status=status.HTTP_200_OK
        )
# sign up
User = get_user_model()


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

        login(request, user)

        return Response(
            {"message": "successful operation"},
            status=status.HTTP_201_CREATED
        )
# sign out
class SignOutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        logout(request)
        return Response(
            {"message": "successful operation"},
            status=status.HTTP_200_OK
        )