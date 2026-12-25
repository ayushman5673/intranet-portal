from django.db import models
from django.utils import timezone
from django.utils.text import slugify
from django.core.exceptions import ValidationError

class Notice(models.Model):
    CATEGORY_CHOICES = [
        ('NOTICE', 'General Notice'),
        ('CIRCULAR', 'Office Circular'),
        ('TENDER', 'Tender Notification'),
        ('NEWS', 'Departmental News'),
    ]

    title = models.CharField(max_length=255, help_text="Title of the notice or announcement")
    notice_no = models.CharField(max_length=100, blank=True, help_text="Official document or circular reference number")
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='NOTICE', help_text="Type classification of notice")
    content = models.TextField(blank=True, help_text="Detailed description or content of the notice")
    file = models.FileField(upload_to='notices/', blank=True, null=True, help_text="Optional downloadable PDF, Word, or Image file")
    publish_date = models.DateField(default=timezone.now, help_text="Publication date")
    expiry_date = models.DateField(blank=True, null=True, help_text="Optional date when this notice expires and is hidden from main view")
    is_pinned = models.BooleanField(default=False, help_text="If checked, this notice will be highlighted and pinned to the top")
    external_url = models.CharField(
        max_length=500,
        blank=True,
        null=True,
        verbose_name="External URL",
        help_text="Optional target URL (absolute or relative, e.g. https://example.com) to redirect users directly"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_pinned', '-publish_date', '-created_at']

    def __str__(self):
        if self.notice_no:
            return f"[{self.notice_no}] {self.title}"
        return self.title

    @property
    def is_expired(self):
        """Checks if the notice has passed its expiry date."""
        if self.expiry_date:
            return timezone.now().date() > self.expiry_date
        return False

    @property
    def is_active(self):
        """Checks if the notice is currently active based on publish and expiry dates."""
        today = timezone.now().date()
        if self.expiry_date and today > self.expiry_date:
            return False
        return today >= self.publish_date

    @property
    def filename(self):
        """Returns the base name of the uploaded file attachment."""
        import os
        if self.file:
            return os.path.basename(self.file.name)
        return ""

    @property
    def url(self):
        from django.urls import reverse, NoReverseMatch
        if self.file:
            try:
                return reverse('resources:download_resource', args=[self.id]) + "?type=notice"
            except NoReverseMatch:
                return reverse('dashboard:download_resource', args=[self.id]) + "?type=notice"
        if self.external_url:
            return self.external_url
        try:
            return reverse('notices:notice_detail', args=[self.id])
        except NoReverseMatch:
            return reverse('dashboard:notice_detail', args=[self.id])



class ResourceCategory(models.Model):
    name = models.CharField(max_length=100, unique=True, help_text="Departmental or structural category, e.g. HR, Finance, IT")
    slug = models.SlugField(max_length=100, unique=True, blank=True)

    class Meta:
        verbose_name = "Resource Category"
        verbose_name_plural = "Resource Categories"
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Resource(models.Model):
    TYPE_CHOICES = [
        ('FORM', 'Official Form'),
        ('POLICY', 'Company Policy'),
        ('GUIDELINE', 'Procedural Guideline'),
        ('MANUAL', 'Operational Manual'),
        ('OTHER', 'Other Document'),
    ]

    title = models.CharField(max_length=255, help_text="Title of the document or form")
    description = models.TextField(blank=True, help_text="Short description of the document contents")
    resource_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='FORM', help_text="Type classification of resource")
    category = models.ForeignKey(ResourceCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='resources', help_text="Associated department or category")
    file_primary = models.FileField(upload_to='resources/', blank=True, null=True, help_text="The primary downloadable document (optional if URL or 'Is Page/Folder' is set)")
    file_primary_label = models.CharField(max_length=50, blank=True, null=True, help_text="Label for the primary file (e.g. English, Win, Main)")
    file_secondary = models.FileField(upload_to='resources/', null=True, blank=True, help_text="Optional secondary downloadable document")
    file_secondary_label = models.CharField(max_length=50, blank=True, null=True, help_text="Label for the secondary file (e.g. Hindi, Mac)")
    url = models.CharField(max_length=500, blank=True, null=True, help_text="Optional target URL (absolute or relative, e.g. https://google.com or /notices/) instead of uploading files")
    is_page = models.BooleanField(default=False, verbose_name="Is Page/Folder", help_text="If checked, this resource acts as a container page/directory for sub-documents.")
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='sub_resources', help_text="Parent page/directory if this is a sub-document")
    publish_date = models.DateField(null=True, blank=True, verbose_name="Publish Date", help_text="The date when this resource was originally issued/published. Leave blank if not available (will show 'N/A' on frontend).")
    badge_expiry_date = models.DateField(blank=True, null=True, verbose_name="New Badge Expiry Date", help_text="Optional date until which a 'NEW' badge is shown for this resource/folder on the dashboard")
    uploaded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    download_count = models.IntegerField(default=0, help_text="Total downloads recorded")
    order = models.IntegerField(default=0, help_text="Custom ordering position (lower numbers display first)")
    is_archived = models.BooleanField(default=False, help_text="Archive this resource to hide it from active dashboard lists.")
    archived_at = models.DateTimeField(null=True, blank=True, help_text="Date and time when this resource was archived")

    class Meta:
        ordering = ['order', '-publish_date', '-uploaded_at']

    def clean(self):
        from django.core.exceptions import ValidationError
        super().clean()
        if not self.is_page and not self.file_primary and not self.url:
            raise ValidationError("Either a primary file, a URL, or 'Is Page/Folder' must be set.")
        if self.file_secondary:
            if not self.file_primary_label or not self.file_secondary_label:
                raise ValidationError("Both primary and secondary file labels must be provided when uploading two files.")
        else:
            self.file_primary_label = None
            self.file_secondary_label = None

    def save(self, *args, **kwargs):
        if self.pk is None and (self.order == 0 or self.order is None):
            sibling_qs = Resource.objects.filter(parent=self.parent, category=self.category)
            max_order = sibling_qs.aggregate(models.Max('order'))['order__max']
            self.order = (max_order or 0) + 1
        super().save(*args, **kwargs)

    def __str__(self):
        return f"[{self.get_resource_type_display()}] {self.title}"


    @property
    def filename(self):
        import os
        if self.file_primary:
            return os.path.basename(self.file_primary.name)
        return ""

    @property
    def show_new_badge(self):
        from django.utils import timezone
        if self.badge_expiry_date:
            return timezone.now().date() <= self.badge_expiry_date
        return False
    
    @property
    def file_extension(self):
        import os
        if not self.file_primary:
            return ""
        _, ext = os.path.splitext(self.file_primary.name)
        return ext.lower().replace('.', '')

    @property
    def file_secondary_extension(self):
        import os
        if not self.file_secondary:
            return ""
        _, ext = os.path.splitext(self.file_secondary.name)
        return ext.lower().replace('.', '')


class QuickLink(models.Model):
    CATEGORY_CHOICES = [
        ('SYSTEMS', 'Internal Enterprise Systems'),
        ('DEPARTMENTS', 'Departmental Links'),
        ('UTILITIES', 'Useful Utilities'),
    ]

    title = models.CharField(max_length=100, help_text="Display title for the link")
    description = models.TextField(blank=True, help_text="Short description of the link or its contents")
    url = models.CharField(max_length=255, blank=True, null=True, help_text="Target URL (optional if document is uploaded or 'Is Page/Folder' is checked)")
    document = models.FileField(upload_to='quick_links/', blank=True, null=True, help_text="Upload a document to link to instead of a URL")
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='SYSTEMS', help_text="Category grouping for the link")
    icon = models.CharField(max_length=50, default='fa-link', help_text="FontAwesome 6 class name (e.g. fa-database, fa-users, fa-globe)")
    is_page = models.BooleanField(default=False, verbose_name="Is Page/Folder", help_text="If checked, this quick link acts as a container/page for sub-links.")
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='sub_links', help_text="Parent link if this is a sub-link")
    publish_date = models.DateField(null=True, blank=True, verbose_name="Publish Date", help_text="The date when this link/document was published. Leave blank if not available.")
    order = models.IntegerField(default=0, help_text="Ordering position index (lower numbers display first)")
    open_in_new_tab = models.BooleanField(default=True, verbose_name="Open in New Tab", help_text="If checked, this link will open in a new browser tab.")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', 'title']
        verbose_name = "Quick Link"
        verbose_name_plural = "Quick Links"

    def __str__(self):
        return f"[{self.get_category_display()}] {self.title}"

    def clean(self):
        super().clean()
        if not self.is_page and not self.url and not self.document:
            raise ValidationError("Either a Target URL, a Document, or 'Is Page/Folder' must be set.")

    def save(self, *args, **kwargs):
        if self.pk is None and (self.order == 0 or self.order is None):
            sibling_qs = QuickLink.objects.filter(parent=self.parent, category=self.category)
            max_order = sibling_qs.aggregate(models.Max('order'))['order__max']
            self.order = (max_order or 0) + 1
        super().save(*args, **kwargs)


    @property
    def get_url(self):
        if self.is_page:
            from django.urls import reverse
            return reverse('dashboard:quicklink_detail', kwargs={'pk': self.pk})
        if self.document:
            return self.document.url
        return self.url or '#'
