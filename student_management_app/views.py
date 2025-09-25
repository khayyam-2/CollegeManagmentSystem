from django.shortcuts import render, redirect, HttpResponseRedirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.hashers import make_password
from django.http import HttpResponse
from django.core.exceptions import ObjectDoesNotExist
from .models import CustomUser, Staffs, Students, AdminHOD, Courses, SessionYearModel

def home(request):
    return render(request, 'home.html')

def contact(request):
    return render(request, 'contact.html')

def loginUser(request):
    return render(request, 'login_page.html')

def doLogin(request):
    if request.method == 'POST':
        email_id = request.POST.get('email')
        password = request.POST.get('password')

        if not (email_id and password):
            messages.error(request, "Please provide all the details!")
            return render(request, 'login_page.html')

        try:
            username = email_id.split('@')[0].split('.')[0]
        except (IndexError, AttributeError):
            messages.error(request, "Invalid email format!")
            return render(request, 'login_page.html')

        user = authenticate(request, username=username, password=password)
        
        if user is None:
            messages.error(request, "Invalid Login Credentials!")
            return render(request, 'login_page.html')

        login(request, user)

        # Enhanced redirect logic with URL names
        if user.user_type == CustomUser.STUDENT:
            return redirect('student_home')
        elif user.user_type == CustomUser.STAFF:
            return redirect('staff_home')
        elif user.user_type == CustomUser.HOD:
            return redirect('admin_home')
        else:
            messages.warning(request, "Unknown user type!")
            return redirect('home')
    
    return render(request, 'login_page.html')

def registration(request):
    return render(request, 'registration.html')

def doRegistration(request):
    if request.method != "POST":
        return HttpResponse("Invalid request method", status=405)

    # Extract form data
    form_data = {
        'first_name': request.POST.get('first_name'),
        'last_name': request.POST.get('last_name'),
        'email': request.POST.get('email'),
        'password': request.POST.get('password'),
        'confirm_password': request.POST.get('confirmPassword')
    }

    # Validation checks
    if any(not value for value in form_data.values()):
        messages.error(request, 'Please provide all the required fields!')
        return render(request, 'registration.html', {'form_data': form_data})

    if form_data['password'] != form_data['confirm_password']:
        messages.error(request, 'Passwords do not match!')
        return render(request, 'registration.html', {'form_data': form_data})

    if CustomUser.objects.filter(email=form_data['email']).exists():
        messages.error(request, 'Email already registered!')
        return render(request, 'registration.html', {'form_data': form_data})

    # Determine user type from email
    try:
        user_type = get_user_type_from_email(form_data['email'])
        if not user_type:
            raise ValueError
    except (ValueError, IndexError):
        messages.error(request, "Invalid email format! Use: username.type@domain")
        return render(request, 'registration.html', {'form_data': form_data})

    # Create username
    username = form_data['email'].split('@')[0].split('.')[0]
    if CustomUser.objects.filter(username=username).exists():
        messages.error(request, 'Username already exists!')
        return render(request, 'registration.html', {'form_data': form_data})

    # Get or create default course and session year
    try:
        course = Courses.objects.get(id=1)
        session_year = SessionYearModel.objects.get(id=1)
    except ObjectDoesNotExist as e:
        messages.error(request, f'System configuration error: {str(e)}')
        return render(request, 'registration.html', {'form_data': form_data})

    # Create user
    try:
        user = CustomUser.objects.create_user(
            username=username,
            email=form_data['email'],
            password=form_data['password'],
            user_type=user_type,
            first_name=form_data['first_name'],
            last_name=form_data['last_name']
        )
    except Exception as e:
        messages.error(request, f'Registration failed: {str(e)}')
        return render(request, 'registration.html', {'form_data': form_data})

    # Create profile based on user type
    try:
        if user_type == CustomUser.STAFF:
            Staffs.objects.create(admin=user)
        elif user_type == CustomUser.STUDENT:
            Students.objects.create(admin=user, course_id=course, session_year_id=session_year)
        elif user_type == CustomUser.HOD:
            AdminHOD.objects.create(admin=user)
    except Exception as e:
        user.delete()  # Rollback user creation
        messages.error(request, f'Profile creation failed: {str(e)}')
        return render(request, 'registration.html', {'form_data': form_data})

    messages.success(request, 'Registration successful! Please login.')
    return redirect('login')

def logout_user(request):
    logout(request)
    return redirect('home')

def get_user_type_from_email(email):
    """Extracts user type from email format: username.type@domain"""
    try:
        prefix = email.split('@')[0]
        user_type_str = prefix.split('.')[1].lower()
        return {
            'staff': CustomUser.STAFF,
            'student': CustomUser.STUDENT,
            'hod': CustomUser.HOD
        }[user_type_str]
    except (IndexError, KeyError):
        return None