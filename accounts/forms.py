from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.conf import settings
from .models import User

class RegisterForm(UserCreationForm):
    first_name = forms.CharField(label="Имя", max_length=150)
    last_name = forms.CharField(label="Фамилия", max_length=150)
    email = forms.EmailField(label="Учебная электронная почта")

    class Meta:
        model = User
        fields = ("first_name", "last_name", "email")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        domains = settings.STUDENT_EMAIL_DOMAINS
        if domains:
            domain = email.rsplit("@", 1)[-1]
            if domain not in domains:
                raise forms.ValidationError("Регистрация доступна только с почтой разрешённого учебного заведения.")
        return email

class LoginForm(AuthenticationForm):
    username = forms.EmailField(label="Электронная почта")
    password = forms.CharField(label="Пароль", widget=forms.PasswordInput)
