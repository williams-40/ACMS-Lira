from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from .forms import UserRegistrationForm, UserLoginForm
from .forms import SubmitComplaintForm
from django.shortcuts import get_object_or_404
from complaints.models import ComplaintAttachment   # ← add this import
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.contrib import messages
from django.conf import settings
from django.shortcuts import render, get_object_or_404
from complaints.models import Complaint
from complaints.models import Complaint, ComplaintAssignment, ComplaintComment
from django.core.paginator import Paginator
from complaints.models import Notification
from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from complaints.models import Complaint, ComplaintAssignment, ComplaintComment, Notification, ComplaintStatus
from accounts.models import User
from complaints.notifications import send_notification  # add this at top
from complaints.models import ComplaintStatus   # add this at the top
from complaints.notifications import send_notification  # add this at top


def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            # Set default role (citizen) – the form no longer has a role field
            user.role = 'citizen'
            user.set_password(form.cleaned_data['password'])
            user.save()
            login(request, user)
            messages.success(request, f'Welcome {user.username}! Your account has been created.')
            return redirect('home')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserRegistrationForm()
    
    # Add hide_navbar to context
    return render(request, 'accounts/register.html', {'form': form, 'hide_navbar': True})


def login_view(request):
    # If already logged in, redirect to appropriate page
    if request.user.is_authenticated:
        if request.user.role == 'admin':
            return redirect('dashboard:home')
        else:
            return redirect('home')   # or 'my_complaints' page

    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {username}!')
                # Redirect based on role
                if user.role == 'admin':
                    return redirect('dashboard:home')
                else:
                    return redirect('home')
            else:
                messages.error(request, 'Invalid username or password.')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = UserLoginForm()

    return render(request, 'accounts/login.html', {'form': form, 'hide_navbar': True})
def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('accounts:login')

def home_view(request):
    
    return render(request, 'accounts/home.html')

def about_view(request):
    return render(request, 'accounts/about.html')

def complaint_categories_view(request):
    return render(request, 'accounts/categories.html')

def explore_lira_view(request):
    return render(request, 'accounts/explore.html')

def check_status_view(request):
    return render(request, 'accounts/check_status.html')

def faq_view(request):
    return render(request, 'accounts/faq.html')

def dashboard_view(request):
    return render(request, 'accounts/dashboard.html')


@login_required
def submit_complaint_view(request):
    if request.method == 'POST':
        form = SubmitComplaintForm(request.POST, request.FILES)
        if form.is_valid():
            complaint = form.save(commit=False)
            if request.user.is_authenticated:
                complaint.citizen = request.user
            else:
                complaint.citizen = None   # requires null=True in model

            # --- Set status to 'submitted' ---
            submitted_status = ComplaintStatus.objects.get(status_name='submitted')
            complaint.status = submitted_status
            # ---------------------------------

            complaint.save()
            
            # Handle multiple file attachments
            files = request.FILES.getlist('attachments')
            for f in files:
                ComplaintAttachment.objects.create(
                    complaint=complaint,
                    file=f,
                    uploaded_by=request.user if request.user.is_authenticated else None
                )
            
            # --- CREATE NOTIFICATION FOR THE CITIZEN ---
            if complaint.citizen:
                notif = Notification.objects.create(
                    user=complaint.citizen,
                    notification_type='email',
                    message=f'Your complaint "{complaint.title}" (Ref: {complaint.reference_number}) has been submitted successfully. We will keep you updated.',
                    is_sent=False
                )
                send_notification(notif)   # <-- send email immediately
            # --- END NOTIFICATION ---
            
            # AJAX response
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'success': True, 'reference_number': complaint.reference_number})
            
            messages.success(request, f'Complaint submitted! Your reference number is {complaint.reference_number}')
            return redirect('check_status')
        else:
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                errors = {}
                for field, error_list in form.errors.items():
                    errors[field] = [str(error) for error in error_list]
                return JsonResponse({'success': False, 'error': errors}, status=400)
            else:
                return render(request, 'accounts/submit_complaint.html', {'form': form})
    else:
        form = SubmitComplaintForm()

    return render(request, 'accounts/submit_complaint.html', {'form': form})

def check_status_view(request):
    complaint = None
    not_found = False
    if request.method == 'POST':
        ref = request.POST.get('reference_number', '').strip()
        if ref:
            try:
                # Use iexact to ignore case
                complaint = Complaint.objects.get(reference_number__iexact=ref)
            except Complaint.DoesNotExist:
                not_found = True
    recent_complaints = Complaint.objects.all().order_by('-timestamp')[:5]
    return render(request, 'accounts/check_status.html', {
        'complaint': complaint,
        'not_found': not_found,
        'recent_complaints': recent_complaints,
    })




def is_admin(user):
    return user.is_authenticated and user.role == 'admin'

def is_staff_or_admin(user):
    return user.is_authenticated and user.role in ['admin', 'staff']

@login_required
@user_passes_test(is_staff_or_admin)
def complaint_detail_view(request, ref):
    complaint = get_object_or_404(Complaint, reference_number=ref)
    
    # Staff can only see complaints assigned to them
    if request.user.role == 'staff' and not complaint.assignments.filter(assigned_to=request.user).exists():
        messages.error(request, 'Access denied.')
        return redirect('complaint_list')   # make sure this URL exists
    
    if request.method == 'POST':
        # Update status
        new_status_id = request.POST.get('status')
        if new_status_id:
            old_status = complaint.status
            complaint.status_id = new_status_id
            complaint.save()
            if complaint.citizen and (not old_status or old_status.id != int(new_status_id)):
                notif = Notification.objects.create(
                    user=complaint.citizen,
                    notification_type='email',
                    message=f'Your complaint {complaint.reference_number} status changed to "{complaint.status.get_status_name_display()}".',
                    is_sent=False
                )
                send_notification(notif)   # <-- send email
            messages.success(request, 'Status updated.')
        
        # Assign to staff (admin only)
        assign_to = request.POST.get('assign_to')
        if assign_to and request.user.role == 'admin':
            staff_user = get_object_or_404(User, id=assign_to, role='staff')
            ComplaintAssignment.objects.create(
                complaint=complaint,
                assigned_to=staff_user,
                department=complaint.category.department if complaint.category else None,
                status='assigned'
            )
            if complaint.citizen:
                notif = Notification.objects.create(
                    user=complaint.citizen,
                    notification_type='email',
                    message=f'Your complaint {complaint.reference_number} has been assigned to {staff_user.username}.',
                    is_sent=False
                )
                send_notification(notif)
            messages.success(request, f'Assigned to {staff_user.username}')
        
        # Add internal note
        note = request.POST.get('internal_note')
        if note:
            ComplaintComment.objects.create(
                complaint=complaint,
                user=request.user,
                comment=note,
                is_internal=True
            )
            if complaint.citizen:
                notif = Notification.objects.create(
                    user=complaint.citizen,
                    notification_type='email',
                    message=f'New update on your complaint {complaint.reference_number}: "{note[:100]}"',
                    is_sent=False
                )
                send_notification(notif)
            messages.success(request, 'Note added.')
        
        return redirect('complaint_detail', ref=complaint.reference_number)
    
    # --- GET: display complaint details and timeline ---
    assignments = complaint.assignments.all().order_by('assigned_at')
    timeline = []
    
    timeline.append({
        'title': 'Submitted',
        'description': 'Complaint submitted by citizen.',
        'actor': complaint.citizen.username if complaint.citizen else 'Anonymous',
        'timestamp': complaint.timestamp,
    })
    
    if assignments.exists():
        assign = assignments.first()
        department_name = assign.department.name if assign.department else 'Public Works'
        assigned_to_name = assign.assigned_to.username if assign.assigned_to else 'Staff'
        timeline.append({
            'title': 'Assigned',
            'description': f'Assigned to {department_name}.',
            'actor': f'{assigned_to_name} (Admin)',
            'timestamp': assign.assigned_at,
        })
    
    if complaint.status and complaint.status.status_name in ['in_progress', 'resolved']:
        timeline.append({
            'title': 'In Progress',
            'description': 'Field team dispatched and assessment started.',
            'actor': 'Department Staff',
            'timestamp': complaint.timestamp,   # placeholder
        })
    
    if complaint.status and complaint.status.status_name == 'resolved':
        timeline.append({
            'title': 'Resolved',
            'description': 'Issue resolved. Complaint closed.',
            'actor': 'Department Staff',
            'timestamp': complaint.timestamp,
        })
    
    timeline.sort(key=lambda x: x['timestamp'])
    
    staff_list = User.objects.filter(role='staff') if request.user.role == 'admin' else []
    comments = complaint.comments.filter(is_internal=True).order_by('-created_at')
    assignments_history = complaint.assignments.all().order_by('-assigned_at')
    
    context = {
        'complaint': complaint,
        'timeline': timeline,
        'assignments': assignments_history,
        'staff_list': staff_list,
        'comments': comments,
    }
    return render(request, 'accounts/complaint_detail.html', context)

@login_required
def my_complaints_view(request):
    # Only show complaints submitted by the current user
    complaints = Complaint.objects.filter(citizen=request.user).order_by('-timestamp')
    
    # Paginate (10 per page)
    paginator = Paginator(complaints, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'accounts/my_complaints.html', {'complaints': page_obj})



@login_required
def notifications_view(request):
    # Get notifications for the logged‑in user, newest first
    notifications = Notification.objects.filter(user=request.user).order_by('-timestamp')
    return render(request, 'accounts/notifications.html', {'notifications': notifications})