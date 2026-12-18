import re

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from apps.tasks.models import Label, Task

User = get_user_model()


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = (
            "title",
            "description",
            "status",
            "priority",
            "due_date",
            "labels",
        )
        widgets = {
            "due_date": forms.DateTimeInput(
                attrs={
                    "type": "datetime-local"   
                },
            ),    
        }
        
    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user")
        super().__init__(*args, **kwargs)

        self.fields["labels"].queryset = Label.objects.filter(
            owner = user
        )


class TaskEditForm(TaskForm):
    completed_at = forms.DateTimeField(
        required=False,
        input_formats=["%Y-%m-%dT%H:%M"],
        widget=forms.DateTimeInput(
            format="%Y-%m-%dT%H:%M",
            attrs={
                "type": "datetime-local",
            },
        ),
        label="Completed on",
    )
    
    class Meta(TaskForm.Meta):
        fields = TaskForm.Meta.fields + ("completed_at",)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance.status != Task.Status.COMPLETED:
            self.fields.pop("completed_at")


class LoginForm(forms.Form):
    email = forms.EmailField()
    password = forms.CharField(
        widget=forms.PasswordInput    
    )
    

class RegistrationForm(forms.Form):
    username = forms.CharField(
        max_length=150,    
    )
    email = forms.EmailField()
    password = forms.CharField(
        widget=forms.PasswordInput    
    )
    password_confirm = forms.CharField(
        widget=forms.PasswordInput    
    )

    def clean_email(self):
        email = self.cleaned_data["email"]
        
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "A user with this email already exists."
            )
        return email
    
    def clean_password(self):
        password = self.cleaned_data["password"]
        
        try:
            validate_password(password)
        except ValidationError as error:
            raise forms.ValidationError(error.messages)
        
        return password
    
    def clean(self):
        cleaned_data = super().clean()
        
        password = cleaned_data.get("password")
        password_confirm = cleaned_data.get("password_confirm")
        
        if(
            password
            and password_confirm
            and password != password_confirm 
        ):
            self.add_error(
            "password_confirm",
            "Passwords do not match.",
            )
        
        return cleaned_data
    
    def clean_username(self):
        username = self.cleaned_data["username"]
        
        if not re.fullmatch(r"[A-Za-z0-9_]+", username):
            raise forms.ValidationError(
                "Username can only contain letters, numbers, and underscores."    
            )

        if User.objects.filter(username=username).exists():
            raise forms.ValidationError(
                "This username is already taken."    
            )

        prohibited_usernames = {
            "admin",
            "administrator",
            "root",
            "support",
        }
        
        if username.lower() in prohibited_usernames:
            raise forms.ValidationError(
                "This username is not allowed."    
            )
        
        return username


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = (
            "username",
            "email",
            "first_name",
            "last_name",
            "phone_number",
            "avatar",
            "mantra",
        )

        widgets = {
            "mantra": forms.Textarea(attrs={
                "rows": 3,
            }),
        }
        
    def clean_email(self):
        email = self.cleaned_data["email"]     

        existing_user = User.objects.filter(
            email__iexact=email
        ).exclude(
            pk=self.instance.pk
        )
        
        if existing_user.exists():
            raise forms.ValidationError(
                "A user with this email already exists."  
            )
        
        return email


class ChangePasswordForm(forms.Form):
    current_password = forms.CharField(
        label="Current password",
        widget=forms.PasswordInput,    
    )

    new_password = forms.CharField(
        label="New password",
        widget=forms.PasswordInput,    
    )
    
    confirm_password = forms.CharField(
        label="Confirm new password",
        widget=forms.PasswordInput,    
    )


    def __init__(self, *args, user,**kwargs):
        super().__init__(*args, **kwargs)
        self.user=user


    def clean_current_password(self):
        password = self.cleaned_data["current_password"]
        
        if not self.user.check_password(password):
            raise forms.ValidationError(
                "Your current password is incorrect."    
            )
        
        return password


    def clean_new_password(self):
        password = self.cleaned_data["new_password"]

        validate_password(
            password,
            self.user,
        )
        
        return password
    

    def clean(self):
        cleaned_data = super().clean()
        
        new_password = cleaned_data.get("new_password")
        confirm_password = cleaned_data.get("confirm_password")

        if (
            new_password
            and confirm_password
            and new_password != confirm_password
        ):
            self.add_error(
                "confirm_password",
                "The new passwords do not match.",
            )
        
        return cleaned_data

