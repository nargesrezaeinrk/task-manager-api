from django import forms
from django.contrib.admin.forms import AdminAuthenticationForm


class EmailAdminAuthenticationForm(AdminAuthenticationForm):
    username = forms.EmailField(
        label = "Email Address",
        widget=forms.EmailInput(attrs={"autofocus": True}),
    )