from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout
from django.core.mail import send_mail
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.contrib.auth import get_user_model
from .forms import RegisterForm, LoginForm
from .tokens import email_verification_token

User = get_user_model()

def register_view(request):
    if request.user.is_authenticated:
        return redirect("listings:list")
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = True
            user.email_verified = False
            user.save()
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = email_verification_token.make_token(user)
            verify_url = request.build_absolute_uri(
                reverse("accounts:verify_email", kwargs={"uidb64": uid, "token": token})
            )
            send_mail(
                "Подтверждение почты — CampusMarket",
                f"Здравствуйте, {user.first_name}! Для подтверждения почты откройте ссылку: {verify_url}",
                settings.DEFAULT_FROM_EMAIL,
                [user.email],
                fail_silently=False,
            )
            messages.success(request, "Аккаунт создан. Ссылка подтверждения выведена в консоль разработки или отправлена на почту.")
            return redirect("accounts:login")
    else:
        form = RegisterForm()
    return render(request, "accounts/register.html", {"form": form})

def verify_email_view(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = get_object_or_404(User, pk=uid)
    except (TypeError, ValueError, OverflowError):
        user = None
    if user is not None and email_verification_token.check_token(user, token):
        user.email_verified = True
        user.save(update_fields=["email_verified"])
        messages.success(request, "Электронная почта подтверждена. Теперь вы можете пользоваться CampusMarket.")
    else:
        messages.error(request, "Ссылка подтверждения недействительна или устарела.")
    return redirect("accounts:login")

def login_view(request):
    if request.user.is_authenticated:
        return redirect("listings:list")
    form = LoginForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        if not user.email_verified and not user.is_superuser:
            messages.error(request, "Сначала подтвердите электронную почту по ссылке из письма.")
        else:
            login(request, user)
            return redirect("listings:list")
    return render(request, "accounts/login.html", {"form": form})

def logout_view(request):
    if request.method == "POST":
        logout(request)
        messages.info(request, "Вы вышли из аккаунта.")
    return redirect("listings:list")
