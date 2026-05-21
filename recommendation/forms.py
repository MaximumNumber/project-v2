from django import forms
from django.contrib.auth import get_user_model

User = get_user_model()

class RegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(), label="كلمة المرور")

    class Meta:
        model = User
        fields = ["full_name", "email", "password"]