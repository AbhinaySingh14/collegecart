from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import StudentRegistrationForm, StudentLoginForm, StudentProfileUpdateForm
from .models import Student


def register_view(request):
    # Create an empty form, or fill it with submitted POST data
    form = StudentRegistrationForm(request.POST or None)

    if form.is_valid():
        user = form.save()                                        # Save new student to database
        login(request, user)                                      # Log them in immediately after registering
        messages.success(request, "Account created successfully!")# Show success message on next page
        return redirect('marketplace:home')                       # Send them to the home page

    # If form not submitted or has errors, render the register page with the form
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    # AuthenticationForm takes 'data' not 'request.POST' directly
    form = StudentLoginForm(data=request.POST or None)

    if form.is_valid():
        user = form.get_user()      # Get the authenticated user object from the form
        login(request, user)        # Start a session for this user
        messages.success(request, f"welcome back {user.full_name}!👋")
        return redirect('marketplace:home')

    # If credentials wrong or form empty, show login page again with errors
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)                 # Destroy the user's session
    return redirect('accounts:login')


@login_required
def profile_view(request):
    
    # Get all listings by the logged-in student
    listings = request.user.listings.all()
    active_count = listings.filter(is_available=True).count()
    edit_form = StudentProfileUpdateForm(instance=request.user)
    return render(request, 'accounts/profile.html', {
        'listings': listings,
        'active_count': active_count,
        'edit_form': edit_form,
    })


@login_required
def edit_profile_view(request):
    if request.method != 'POST':
        return redirect('accounts:profile')

    form = StudentProfileUpdateForm(
        request.POST,
        request.FILES or None,
        instance=request.user
    )

    if form.is_valid():
        form.save()
        messages.success(request, "Profile updated successfully!")
        return redirect('accounts:profile')
    else:
        # Form has errors — re-render the profile page with the form showing errors
        listings = request.user.listings.all()
        return render(request, 'accounts/profile.html', {
            'edit_form': form,
            'listings': listings,
            'active_count': listings.filter(is_available=True).count(),
            'form_errors': True,
        })

def public_profile_view(request, student_id):
    # Get the student or show 404 if not found
    student = get_object_or_404(Student, student_id=student_id)
    listings = student.listings.filter(is_available=True)
    return render(request, 'accounts/public_profile.html', {
        'student': student,
        'listings': listings,
    })
