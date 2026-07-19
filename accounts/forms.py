from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import Student

class StudentRegistrationForm(UserCreationForm):
    class Meta:
        model = Student
        fields = ['student_id', 'full_name', 'email', 'phone', 'branch', 'current_year', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Remove help text hints — errors will still show on bad input
        self.fields['password1'].help_text = None
        self.fields['password2'].help_text = None
        self.fields['student_id'].help_text = None

class StudentLoginForm(AuthenticationForm):
    username = forms.CharField(label='Student ID')


class StudentProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['full_name', 'phone', 'profile_picture', 'bio', 'branch', 'current_year']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 3}),
            'current_year': forms.Select(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['full_name'].help_text = None
        self.fields['branch'].help_text = None
        self.fields['current_year'].help_text = None
        self.fields['current_year'].empty_label = 'Select current year'
        self.fields['profile_picture'].widget.attrs.update({'accept': 'image/*'})
        self.fields['profile_picture'].required = False

