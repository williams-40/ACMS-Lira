from django.db import models
from django.utils import timezone
from accounts.models import User

class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class ComplaintStatus(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
        ('rejected', 'Rejected'),
    )
    status_name = models.CharField(max_length=20, choices=STATUS_CHOICES, unique=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.get_status_name_display()

class ComplaintCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='categories'
    )
    timestamp = models.DateTimeField(auto_now_add=True)
    keywords = models.TextField(blank=True, null=True, help_text="Comma-separated keywords")

    def __str__(self):
        return self.name

class Complaint(models.Model):
    PRIORITY_CHOICES = (
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.ForeignKey(
        ComplaintCategory,
        on_delete=models.SET_NULL,
        null=True,
        related_name='complaints'
    )
    status = models.ForeignKey(
        ComplaintStatus,
        on_delete=models.SET_NULL,
        null=True,
        default=None,
        related_name='complaints'
    )
    location = models.CharField(max_length=255, blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    reference_number = models.CharField(max_length=50, unique=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    citizen = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='complaints',
        limit_choices_to={'role': 'citizen'},
        null=True,
        blank=True
    )
    # Optional contact fields for the submitter
    submitter_name = models.CharField(max_length=100, blank=True, null=True)
    submitter_email = models.EmailField(blank=True, null=True)
    submitter_phone = models.CharField(max_length=20, blank=True, null=True)
    include_contact = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if not self.reference_number:
            import uuid
            self.reference_number = f"ACMS-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.reference_number} - {self.title}"

class ComplaintAttachment(models.Model):
    complaint = models.ForeignKey(
        Complaint,
        on_delete=models.CASCADE,
        related_name='attachments'
    )
    # FIXED: removed duplicate 'complaint_attachments/' from upload_to
    file = models.FileField(upload_to='%Y/%m/')
    file_type = models.CharField(max_length=50, blank=True, null=True)
    uploaded_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='uploaded_attachments'
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Attachment for {self.complaint.reference_number}"

class ComplaintComment(models.Model):
    complaint = models.ForeignKey(
        Complaint,
        on_delete=models.CASCADE,
        related_name='comments'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='comments'
    )
    comment = models.TextField()
    is_internal = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Comment by {self.user.username} on {self.complaint.reference_number}"

class ComplaintAssignment(models.Model):
    ASSIGNMENT_STATUS_CHOICES = (
        ('assigned', 'Assigned'),
        ('reassigned', 'Reassigned'),
        ('completed', 'Completed'),
    )
    complaint = models.ForeignKey(
        Complaint,
        on_delete=models.CASCADE,
        related_name='assignments'
    )
    assigned_to = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='assigned_complaints',
        limit_choices_to={'role__in': ['staff', 'admin']}
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        related_name='assignments'
    )
    status = models.CharField(max_length=10, choices=ASSIGNMENT_STATUS_CHOICES, default='assigned')
    assigned_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('complaint', 'assigned_to')

    def __str__(self):
        return f"{self.complaint.reference_number} -> {self.assigned_to.username} ({self.status})"

class Notification(models.Model):
    NOTIFICATION_TYPE_CHOICES = (
        ('email', 'Email'),
        ('sms', 'SMS'),
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    notification_type = models.CharField(max_length=5, choices=NOTIFICATION_TYPE_CHOICES)
    message = models.TextField()
    is_sent = models.BooleanField(default=False)
    sent_at = models.DateTimeField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notification to {self.user.username} ({self.notification_type})"