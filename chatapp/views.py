from django.shortcuts import render, redirect
from rest_framework.views import APIView
from rest_framework.response import Response
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from rest_framework.permissions import IsAuthenticated
from .models import Room, Message
from .serializers import RoomSerializers, MessageSerializer
from django.contrib.auth.decorators import login_required
from rest_framework.decorators import api_view, permission_classes


class SignupApi(APIView):
    def post(self, request):
        username = request.data.get('username')
        email = request.data.get('email')
        password = request.data.get('password')

        if not email:
            return Response({"error": "Email is required"}, status=400)

        if not username or not password:
            return Response({"error": "Username and password are required"}, status=400)

        if User.objects.filter(username=username).exists():
            return Response({"Message": "USERNAME EXISTS"}, status=400)

        if User.objects.filter(email=email).exists():
            return Response({"Message": "EMAIL EXISTS"}, status=400)

        User.objects.create_user(username=username, password=password, email=email)
        return Response({"Message": "USER CREATED"}, status=201)

class LoginApi(APIView):
    def post(self, request):
        username_or_email = request.data.get('username')
        password = request.data.get('password')

        if not username_or_email or not password:
            return Response({"error": "Username/Email and password required"}, status=400)

        if "@" in username_or_email:
            try:
                user_obj = User.objects.get(email=username_or_email)
                username = user_obj.username
            except User.DoesNotExist:
                return Response({"error": "Email not found"}, status=400)
        else:
            username = username_or_email

        user = authenticate(username=username, password=password)

        if user:
            login(request, user)
            return Response({"message": "Login Success"}, status=200)

        return Response({"error": "Invalid credentials"}, status=400)


class LogoutApi(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        logout(request)
        return Response({"message": "Logged out"}, status=200)

class CheckLogin(APIView):
    def get(self, request):
        return Response({"Logged_in": request.user.is_authenticated})

class GetAllUsers(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        users = User.objects.exclude(id=request.user.id)
        data = [
            {
                "id": u.id,
                "username": u.username
            }
            for u in users
        ]
        return Response(data)

class CreatePrivateRoom(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        other_user_id = request.data.get("user_id")

        if not other_user_id:
            return Response({"error": "User ID required"}, status=400)

        if int(other_user_id) == request.user.id:
            return Response({"error": "Cannot chat with yourself"}, status=400)

        try:
            other_user = User.objects.get(id=other_user_id)
        except User.DoesNotExist:
            return Response({"error": "User not found"}, status=404)

        users_id = sorted([request.user.id, other_user.id])
        room_name = f"{users_id[0]}_{users_id[1]}"

        room, created = Room.objects.get_or_create(
            name=room_name,
            defaults={"created_by": request.user}
        )

        room.members.add(request.user)
        room.members.add(other_user)

        return Response({
            "room": {
                "id": room.id,
                "name": room.name
            }
        }, status=200)

class PostMessage(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        room_id = request.data.get('room_id')
        text = request.data.get('text')

        if not room_id or not text:
            return Response({"error": "Room or text missing"}, status=400)

        try:
            room = Room.objects.get(id=room_id)
        except Room.DoesNotExist:
            return Response({"error": "Room not found"}, status=404)

        if request.user not in room.members.all():
            return Response({"error": "Not allowed in this room"}, status=403)

        message = Message.objects.create(
            room=room,
            sender=request.user,
            text=text
        )

        serializer = MessageSerializer(message)
        return Response(serializer.data, status=201)


class GetMessage(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, roomid):
        try:
            room = Room.objects.get(id=roomid)
        except Room.DoesNotExist:
            return Response({"error": "Room not found"}, status=404)

        if request.user not in room.members.all():
            return Response({"error": "Not allowed"}, status=403)

        messages = Message.objects.filter(room=room).order_by("timestamp")
        serializer = MessageSerializer(messages, many=True)
        return Response(serializer.data)

@login_required
def users_page(request):
    return render(request, "users.html")


def login_page(request):
    return render(request, "login.html")


def signup_page(request):
    return render(request, "signup.html")


@login_required
def chat_page(request):
    return render(request, "chat.html")

@login_required
def logout_page(request):
    logout(request)
    return redirect("login_page")