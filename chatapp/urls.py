from django.urls import path
from .views import (
    SignupApi, LoginApi, LogoutApi,
    CheckLogin, GetAllUsers,
    CreatePrivateRoom, PostMessage, GetMessage
)
from . import views

urlpatterns = [
    path("signup/", SignupApi.as_view(), name="signup"),
    path("login/", LoginApi.as_view(), name="login"),
    path("logout/", LogoutApi.as_view(), name="logout"),

    path("checklogin/", CheckLogin.as_view(), name="checklogin"),
    path("users/", GetAllUsers.as_view(), name="getallusers"),
    path("room/create/", CreatePrivateRoom.as_view(), name="createprivateroom"),
    path("message/send/", PostMessage.as_view(), name="sendmessage"),
    path("message/<int:roomid>/", GetMessage.as_view(), name="getmessage"),

    path("", views.login_page, name="login_page"), 
    path("logout-page/", views.logout_page, name="logout_page"),        
    path("signup-page/", views.signup_page, name="signup_page"),
    path("users-page/", views.users_page, name="users_page"),
    path("chat-page/", views.chat_page, name="chat_page"),

]