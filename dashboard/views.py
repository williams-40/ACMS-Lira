from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Count, Q
from django.db.models.functions import TruncMonth
from django.core.paginator import Paginator
from complaints.models import Complaint, Department, ComplaintCategory, ComplaintStatus, ComplaintAttachment, User, ComplaintAssignment, ComplaintComment
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from accounts.models import User
from django.db.models import Count
from django.db.models import Count, Q, Avg, F
from datetime import datetime, timedelta
from django.http import HttpResponse
import csv
from django.utils import timezone



def is_admin(user):
    return user.is_authenticated and user.role == 'admin'

@login_required
@user_passes_test(is_admin)
def dashboard_home(request):
    # KPI counts
    total = Complaint.objects.count()
    pending = Complaint.objects.filter(status__status_name='pending').count()
    in_progress = Complaint.objects.filter(status__status_name='in_progress').count()
    resolved = Complaint.objects.filter(status__status_name='resolved').count()
    mttr = 5.0 if resolved > 0 else 0.0

    # Monthly trends
    submitted_by_month = (
        Complaint.objects
        .annotate(month=TruncMonth('timestamp'))
        .values('month')
        .annotate(total=Count('id'))
        .order_by('-month')[:6]
    )
    resolved_by_month = (
        Complaint.objects
        .filter(status__status_name='resolved')
        .annotate(month=TruncMonth('timestamp'))
        .values('month')
        .annotate(total=Count('id'))
        .order_by('-month')[:6]
    )
    resolved_dict = {item['month']: item['total'] for item in resolved_by_month}
    months = []
    submitted_counts = []
    resolved_counts = []
    for item in reversed(submitted_by_month):
        months.append(item['month'].strftime('%b %Y'))
        submitted_counts.append(item['total'])
        resolved_counts.append(resolved_dict.get(item['month'], 0))

    # If no data at all, use dummy data so charts appear
    if not months:
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
        submitted_counts = [5, 8, 12, 15, 20, 25]
        resolved_counts = [3, 5, 8, 10, 15, 18]

    # Department distribution
    dept_data = Department.objects.annotate(num_complaints=Count('assignments')).values('name', 'num_complaints')
    dept_labels = [d['name'] for d in dept_data if d['num_complaints'] > 0]
    dept_values = [d['num_complaints'] for d in dept_data if d['num_complaints'] > 0]

    if not dept_labels:
        dept_labels = ['Public Works', 'Sanitation', 'Health', 'Electrical']
        dept_values = [6, 5, 4, 3]

    # Recent complaints
    recent_complaints = Complaint.objects.select_related('category', 'category__department', 'status').order_by('-timestamp')[:5]

    # Prepare chart data as a dictionary
    chart_data = {
        'months': months,
        'submitted_counts': submitted_counts,
        'resolved_counts': resolved_counts,
        'dept_labels': dept_labels,
        'dept_values': dept_values,
    }

    context = {
        'total': total,
        'pending': pending,
        'in_progress': in_progress,
        'resolved': resolved,
        'mttr': round(mttr, 1),
        'recent_complaints': recent_complaints,
        'chart_data': chart_data,
        # also keep individual variables in case template uses them directly
        'months': months,
        'submitted_counts': submitted_counts,
        'resolved_counts': resolved_counts,
        'dept_labels': dept_labels,
        'dept_values': dept_values,
    }
    return render(request, 'dashboard/dashboard.html', context)

def all_complaints(request):
    search_query = request.GET.get('q', '')
    status_filter = request.GET.get('status', 'all')
    dept_filter = request.GET.get('department', 'all')
    cat_filter = request.GET.get('category', 'all')

    complaints = Complaint.objects.select_related(
        'category', 'category__department', 'status', 'citizen'
    ).all()

    if search_query:
        complaints = complaints.filter(
            Q(reference_number__icontains=search_query) |
            Q(title__icontains=search_query) |
            Q(location__icontains=search_query) |
            Q(citizen__username__icontains=search_query)
        )
    # Change: filter by status_id instead of status__status_name
    if status_filter != 'all' and status_filter.isdigit():
        complaints = complaints.filter(status_id=int(status_filter))
    if dept_filter != 'all':
        complaints = complaints.filter(category__department_id=dept_filter)
    if cat_filter != 'all':
        complaints = complaints.filter(category_id=cat_filter)

    complaints = complaints.order_by('-timestamp')
    paginator = Paginator(complaints, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    departments = Department.objects.all()
    categories = ComplaintCategory.objects.all()
    statuses = ComplaintStatus.objects.all()

    context = {
        'complaints': page_obj,
        'search_query': search_query,
        'status_filter': status_filter,   # this will now be a string like '2' or 'all'
        'dept_filter': dept_filter,
        'cat_filter': cat_filter,
        'departments': departments,
        'categories': categories,
        'statuses': statuses,
        'total_count': complaints.count(),
        'grand_total': Complaint.objects.count(),
    }
    return render(request, 'dashboard/all_complaints.html', context)




@login_required
@user_passes_test(is_admin)
def complaint_detail_admin(request, complaint_id):
    complaint = get_object_or_404(Complaint, id=complaint_id)
    attachments = complaint.attachments.all()

    # Get all departments for assignment dropdown
    departments = Department.objects.all()
    # Get staff members for assignment dropdown
    staff_members = User.objects.filter(role='staff').order_by('username')
    # Get all statuses for the update status dropdown
    statuses = ComplaintStatus.objects.all()

    # Handle POST actions: update status, assign, add note
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'update_status':
            new_status_id = request.POST.get('status')
            if new_status_id:
                old_status = complaint.status
                complaint.status_id = new_status_id
                complaint.save()
                # Create timeline entry
                ComplaintComment.objects.create(
                    complaint=complaint,
                    user=request.user,
                    comment=f'Status changed from {old_status} to {complaint.status}',
                    is_internal=True
                )
                messages.success(request, 'Status updated successfully.')
        elif action == 'assign_complaint':
            assign_to_id = request.POST.get('staff_member')
            department_id = request.POST.get('department')
            if assign_to_id and department_id:
                assign_to = get_object_or_404(User, id=assign_to_id, role='staff')
                dept = get_object_or_404(Department, id=department_id)
                ComplaintAssignment.objects.create(
                    complaint=complaint,
                    assigned_to=assign_to,
                    department=dept,
                    status='assigned'
                )
                messages.success(request, f'Complaint assigned to {assign_to.username}.')
            else:
                messages.error(request, 'Please select both department and staff member.')
        elif action == 'add_note':
            note = request.POST.get('note')
            if note:
                ComplaintComment.objects.create(
                    complaint=complaint,
                    user=request.user,
                    comment=note,
                    is_internal=True
                )
                messages.success(request, 'Note added to timeline.')
        return redirect('dashboard:complaint_detail_admin', complaint_id=complaint.id)

    # Build timeline from comments and assignments
    timeline = []
    # Add submission event
    timeline.append({
        'type': 'submitted',
        'title': 'Submitted',
        'note': 'Complaint submitted by citizen.',
        'actor': complaint.citizen.username if complaint.citizen else 'Anonymous',
        'time': complaint.timestamp,
    })
    # Add assignment events
    for assign in complaint.assignments.all().order_by('assigned_at'):
        timeline.append({
            'type': 'assigned',
            'title': 'Assigned',
            'note': f'Assigned to {assign.assigned_to.username} ({assign.department.name})',
            'actor': request.user.username,  # ideally store who did the assignment
            'time': assign.assigned_at,
        })
    # Add status change events (from comments)
    for comment in complaint.comments.filter(is_internal=True).order_by('created_at'):
        if 'Status changed' in comment.comment:
            timeline.append({
                'type': 'status',
                'title': 'Status changed',
                'note': comment.comment,
                'actor': comment.user.username,
                'time': comment.created_at,
            })
    # Sort by time
    timeline.sort(key=lambda x: x['time'])

    context = {
        'complaint': complaint,
        'attachments': attachments,
        'departments': departments,
        'staff_members': staff_members,
        'statuses': statuses,          # <– added
        'timeline': timeline,
    }
    return render(request, 'dashboard/complaint_detail.html', context)



@login_required
@user_passes_test(is_admin)
def staff_management(request):
    users = User.objects.all().order_by('-date_joined')
    departments = Department.objects.all()

    if request.method == 'POST':
        user_id = request.POST.get('user_id')
        new_role = request.POST.get('role')
        new_department_id = request.POST.get('department')

        if user_id:
            user = get_object_or_404(User, id=user_id)
            if new_role:
                user.role = new_role
                # If role is not staff/admin, clear department
                if new_role not in ['staff', 'admin']:
                    user.department = None
                user.save()
            if new_department_id and new_role in ['staff', 'admin']:
                dept = get_object_or_404(Department, id=new_department_id)
                user.department = dept
                user.save()
            messages.success(request, f'User {user.username} updated.')
        return redirect('dashboard:staff_management')

    context = {
        'users': users,
        'departments': departments,
    }
    return render(request, 'dashboard/staff_management.html', context)



@login_required
@user_passes_test(is_admin)
def department_list(request):
    # Get all departments with count of complaints linked via category->department
    departments = Department.objects.annotate(
        complaint_count=Count('categories__complaints', distinct=True)
    ).order_by('name')

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'add':
            name = request.POST.get('name', '').strip()
            description = request.POST.get('description', '').strip()
            if name:
                dept = Department.objects.create(name=name, description=description)
                messages.success(request, f'Department "{name}" created.')
            else:
                messages.error(request, 'Department name is required.')
        elif action == 'delete':
            dept_id = request.POST.get('dept_id')
            if dept_id:
                dept = get_object_or_404(Department, id=dept_id)
                # optional: check if any complaints are linked (warn but still delete)
                dept.delete()
                messages.success(request, f'Department "{dept.name}" deleted.')
        return redirect('dashboard:departments')

    context = {
        'departments': departments,
    }
    return render(request, 'dashboard/departments.html', context)


@login_required
@user_passes_test(is_admin)
def category_list(request):
    categories = ComplaintCategory.objects.select_related('department').all().order_by('name')
    departments = Department.objects.all()

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'add':
            name = request.POST.get('name', '').strip()
            dept_id = request.POST.get('department')
            keywords = request.POST.get('keywords', '').strip()
            if name and dept_id:
                dept = get_object_or_404(Department, id=dept_id)
                ComplaintCategory.objects.create(
                    name=name,
                    department=dept,
                    keywords=keywords
                )
                messages.success(request, f'Category "{name}" created.')
            else:
                messages.error(request, 'Name and department are required.')
        elif action == 'delete':
            cat_id = request.POST.get('category_id')
            if cat_id:
                cat = get_object_or_404(ComplaintCategory, id=cat_id)
                cat.delete()
                messages.success(request, f'Category "{cat.name}" deleted.')
        return redirect('dashboard:categories')

    context = {
        'categories': categories,
        'departments': departments,
    }
    return render(request, 'dashboard/categories.html', context)



@login_required
@user_passes_test(is_admin)
def reports_view(request):
    # ---------- Complaints by department ----------
    dept_counts = Department.objects.annotate(
        total=Count('categories__complaints', distinct=True)
    ).values('name', 'total').order_by('-total')
    dept_labels = [d['name'] for d in dept_counts if d['total'] > 0]
    dept_data = [d['total'] for d in dept_counts if d['total'] > 0]

    # ---------- Status overview ----------
    status_counts = Complaint.objects.values('status__status_name').annotate(total=Count('id'))
    status_labels = []
    status_data = []
    for s in ['submitted', 'pending', 'in_progress', 'resolved', 'rejected']:
        count = next((item['total'] for item in status_counts if item['status__status_name'] == s), 0)
        status_labels.append(s.replace('_', ' ').title())
        status_data.append(count)

    # ---------- Monthly trends (last 6 months) ----------
    now = timezone.now()
    months = []
    submitted_counts = []
    resolved_counts = []
    for i in range(5, -1, -1):
        month = (now - timedelta(days=30*i)).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        next_month = (month + timedelta(days=32)).replace(day=1)
        submitted = Complaint.objects.filter(timestamp__gte=month, timestamp__lt=next_month).count()
        resolved = Complaint.objects.filter(
            status__status_name='resolved',
            timestamp__gte=month,
            timestamp__lt=next_month
        ).count()
        months.append(month.strftime('%b'))
        submitted_counts.append(submitted)
        resolved_counts.append(resolved)

    # ---------- MTTR by department (days) ----------
    mttr_data = []
    for dept in Department.objects.all():
        resolved_complaints = Complaint.objects.filter(
            category__department=dept,
            status__status_name='resolved'
        )
        if resolved_complaints.exists():
            total_days = 0
            for c in resolved_complaints:
                # Check if resolved_at field exists (optional). If not, use 5 days default.
                if hasattr(c, 'resolved_at') and c.resolved_at:
                    days = (c.resolved_at - c.timestamp).days
                else:
                    days = 5  # placeholder
                total_days += days
            mttr = total_days / resolved_complaints.count()
        else:
            mttr = 0
        # Use full department name for chart label; fallback to first word if needed
        label = dept.name.split()[0] if dept.name.split() else dept.name
        mttr_data.append({'name': label, 'mttr': round(mttr, 1)})

    # Pass chart data as a single dictionary for json_script
    chart_data = {
        'deptLabels': dept_labels,
        'deptData': dept_data,
        'statusLabels': status_labels,
        'statusData': status_data,
        'months': months,
        'submittedCounts': submitted_counts,
        'resolvedCounts': resolved_counts,
        'mttrData': mttr_data,
    }

    context = {
        'chart_data': chart_data,
    }
    return render(request, 'dashboard/reports.html', context)

@login_required
@user_passes_test(is_admin)
def export_reports_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="acms_report_{timezone.now().date()}.csv"'
    writer = csv.writer(response)
    writer.writerow(['Reference', 'Title', 'Status', 'Priority', 'Created', 'Resolved', 'Location'])
    complaints = Complaint.objects.select_related('status').all().order_by('-timestamp')
    for c in complaints:
        # Safely get resolved date if field exists, else empty string
        resolved = ''
        if hasattr(c, 'resolved_at') and c.resolved_at:
            resolved = c.resolved_at.strftime('%Y-%m-%d %H:%M')
        writer.writerow([
            c.reference_number,
            c.title,
            c.status.get_status_name_display() if c.status else '',
            c.get_priority_display(),
            c.timestamp.strftime('%Y-%m-%d %H:%M'),
            resolved,
            c.location or ''
        ])
    return response