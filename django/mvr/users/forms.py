from django.contrib.auth import get_user_model
from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
# from django.contrib.auth.models import User
User = get_user_model()
from django_password_eye.widgets import PasswordEyeWidget
from django_password_eye.fields import PasswordEye


class FloatingPasswordEyeWidget(PasswordEyeWidget):
    template_name = "users/widgets/floating_password_eye.html"


# Customize the registration form
class RegisterForm(UserCreationForm):
    username = forms.CharField(
        label="User name", # Custom label
        widget=forms.TextInput(attrs={
            # 'class': 'form-control',
            'class': 'form-control form-signin form-control-sm fs-6',
            'placeholder': 'Username'
        })
    )

    age = forms.IntegerField(
        label="Age",
        # min_value=0,
        widget=forms.NumberInput(attrs={
            "class": "form-control form-signin form-control-sm fs-6",
            "placeholder": "Age",
            "min": 0,
            "step": 1,
        }),
    ) 

    height = forms.FloatField(
        label="Height",
        min_value=0,
        widget=forms.NumberInput(attrs={
            "class": "form-control form-signin form-control-sm fs-6",
            "placeholder": "Height in cm",
            "step": "any",
        }),
    )

    gender = forms.ChoiceField(
        label="Gender",
        choices=[
            ("-", "Select Gender"),
            ("male", "Male"),
            ("female", "Female"),
        ],
        widget=forms.Select(attrs={
            'class': 'form-select form-signin form-control-sm fs-6',
            'placeholder': 'Select Gender',
        }),
    )

    email = forms.EmailField(
        label="Your Email Address", # Custom label
        widget=forms.EmailInput(attrs={
                'class': 'form-control form-signin form-control-sm fs-6',
                'placeholder': 'e-mail_address@example.com',
                'autocomplete': 'off'
        })
    )

    # Override the password field with PasswordEye
    password1 = PasswordEye(
        label="Password", # Custom label
        widget=PasswordEyeWidget(attrs={
            'class': 'form-control form-signin form-control-sm fs-6',
            'placeholder': 'Password'
        })
    )

    # Override the password field with PasswordEye
    password2 = PasswordEye(
        label="Confirm password", # Custom label
        widget=PasswordEyeWidget(attrs={
            'class': 'form-control form-signin form-control-sm fs-6',
            'placeholder': 'Confirm'
        })
    )

    class Meta:
        model = User
        fields = ('username', 'age', 'height', 'gender', 'email', 'password1', 'password2', )


# Customize the login form with django eye
class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control form-signin form-control-sm fs-6 mb-2',
            'placeholder': 'Username'
        })
    )

    # Override the password field with PasswordEye
    password = PasswordEye(
        widget=FloatingPasswordEyeWidget(attrs={
            'class': 'form-control form-signin form-control-sm fs-6',
            'placeholder': 'Password',
            'data-toggle': 'password',
        }, independent=True)
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].error_messages['required'] = 'A valid username is required.'
        self.fields['password'].error_messages['required'] = 'Your password is required.'
