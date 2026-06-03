from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError
from .models import User
from complaints.models import Complaint, ComplaintCategory

class UserRegistrationForm(forms.ModelForm):
    first_name = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={'placeholder': 'First name'}),
        required=True
    )
    last_name = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={'placeholder': 'Last name'}),
        required=True
    )
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Enter password'}))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Confirm password'}))
    
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'email', 'phone_number', 'password']
        widgets = {
            'username': forms.TextInput(attrs={'placeholder': 'Username'}),
            'email': forms.EmailInput(attrs={'placeholder': 'Email address'}),
            'phone_number': forms.TextInput(attrs={'placeholder': 'Phone number (optional)'}),
        }
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError('Email already registered.')
        return email
    
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')
        if password and confirm_password and password != confirm_password:
            raise ValidationError('Passwords do not match.')
        return cleaned_data
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        # Set a default role – you can change this later if needed
        user.role = 'citizen'
        if commit:
            user.save()
        return user

class UserLoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={'placeholder': 'Username or Email'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Password'}))

class SubmitComplaintForm(forms.ModelForm):
    category = forms.ModelChoiceField(
        queryset=ComplaintCategory.objects.all(),
        empty_label="Select category",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    priority = forms.ChoiceField(
        choices=Complaint.PRIORITY_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    # Contact fields (stored in Complaint model)
    include_contact = forms.BooleanField(required=False, initial=True, label="Include my contact details")
    submitter_name = forms.CharField(required=False, max_length=100)
    submitter_email = forms.EmailField(required=False)
    submitter_phone = forms.CharField(required=False, max_length=20)

    class Meta:
        model = Complaint
        fields = [
            'title', 'description', 'category', 'location', 'priority',
            'include_contact', 'submitter_name', 'submitter_email', 'submitter_phone'
        ]
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Large pothole near Obote roundabout'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Describe the issue, when it started, and any safety concerns...'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Street, ward, landmark...'}),
        }