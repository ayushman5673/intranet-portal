from django import forms
from django.contrib import admin
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import Notice, ResourceCategory, Resource, QuickLink

class ResourceForm(forms.ModelForm):
    server_file_path = forms.CharField(
        required=False,
        label="Or Server File Path",
        help_text="If the file is already on the server, type its path relative to media/ (e.g. resources/large_doc.pdf) instead of choosing a local file."
    )

    class Meta:
        model = Resource
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.file_primary:
            self.fields['server_file_path'].initial = self.instance.file_primary.name

    def save(self, commit=True):
        instance = super().save(commit=False)
        file_uploaded = self.cleaned_data.get('file_primary')
        server_path = self.cleaned_data.get('server_file_path')
        
        # Prioritize local file uploads if they are changed, otherwise fall back to server path
        if 'file_primary' in self.changed_data and file_uploaded:
            instance.file_primary = file_uploaded
        elif 'server_file_path' in self.changed_data and server_path:
            instance.file_primary = server_path
        elif not instance.file_primary and server_path:
            instance.file_primary = server_path
            
        if commit:
            instance.save()
        return instance

class QuickLinkForm(forms.ModelForm):
    server_file_path = forms.CharField(
        required=False,
        label="Or Server File Path",
        help_text="If the document is already on the server, type its path relative to media/ (e.g. quick_links/large_doc.pdf) instead of choosing a local file."
    )

    class Meta:
        model = QuickLink
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.document:
            self.fields['server_file_path'].initial = self.instance.document.name

    def save(self, commit=True):
        instance = super().save(commit=False)
        file_uploaded = self.cleaned_data.get('document')
        server_path = self.cleaned_data.get('server_file_path')
        
        # Prioritize local file uploads if they are changed, otherwise fall back to server path
        if 'document' in self.changed_data and file_uploaded:
            instance.document = file_uploaded
        elif 'server_file_path' in self.changed_data and server_path:
            instance.document = server_path
        elif not instance.document and server_path:
            instance.document = server_path
            
        if commit:
            instance.save()
        return instance

# Customizing Django Admin Page Headers and Titles for Intranet Portal Branding
admin.site.site_header = "Intranet Portal Administration"
admin.site.site_title = "Intranet Admin Portal"
admin.site.index_title = "Welcome to Intranet Portal Management"

@admin.register(Notice)
class NoticeAdmin(admin.ModelAdmin):
    list_display = ('notice_no', 'title', 'category', 'publish_date', 'expiry_date', 'is_pinned', 'active_status', 'expired_status')
    list_filter = ('category', 'is_pinned', 'publish_date', 'expiry_date')
    search_fields = ('title', 'notice_no', 'content')
    date_hierarchy = 'publish_date'
    list_editable = ('is_pinned',)
    fields = ('title', 'notice_no', 'category', 'content', 'file', 'external_url', 'publish_date', 'expiry_date', 'is_pinned')

    def active_status(self, obj):
        return obj.is_active
    active_status.boolean = True
    active_status.short_description = 'Is Active'

    def expired_status(self, obj):
        return obj.is_expired
    expired_status.boolean = True
    expired_status.short_description = 'Is Expired'


class ResourceInline(admin.TabularInline):
    model = Resource
    extra = 1
    fields = ('title', 'resource_type', 'file_primary', 'url', 'publish_date', 'order')

@admin.register(ResourceCategory)
class ResourceCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)
    inlines = [ResourceInline]


class SubResourceInline(admin.TabularInline):
    model = Resource
    fk_name = 'parent'
    extra = 1
    show_change_link = True
    fields = ('title', 'description', 'resource_type', 'is_page', 'file_primary', 'file_primary_label', 'file_secondary', 'file_secondary_label', 'url', 'publish_date', 'badge_expiry_date', 'order')



@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    form = ResourceForm
    list_display = ('title', 'resource_type', 'category', 'is_page', 'parent', 'url', 'publish_date', 'badge_expiry_date', 'order', 'uploaded_at', 'is_archived', 'download_count')
    list_filter = ('resource_type', 'category', 'is_page', 'is_archived', 'publish_date')
    list_editable = ('order',)
    search_fields = ('title', 'description')
    readonly_fields = ('download_count', 'uploaded_at')
    inlines = [SubResourceInline]
    fields = ('title', 'description', 'resource_type', 'category', 'is_page', 'parent', 'file_primary', 'server_file_path', 'file_primary_label', 'file_secondary', 'file_secondary_label', 'url', 'publish_date', 'badge_expiry_date', 'order', 'is_archived', 'uploaded_at', 'download_count')

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.resolver_match and request.resolver_match.url_name == f'{self.opts.app_label}_{self.opts.model_name}_changelist':
            return qs.filter(parent__isnull=True)
        return qs


class SubQuickLinkInline(admin.TabularInline):
    model = QuickLink
    fk_name = 'parent'
    extra = 1
    show_change_link = True
    fields = ('title', 'description', 'url', 'document', 'category', 'icon', 'is_page', 'publish_date', 'order', 'open_in_new_tab')



@admin.register(QuickLink)
class QuickLinkAdmin(admin.ModelAdmin):
    form = QuickLinkForm
    list_display = ('title', 'url', 'document', 'category', 'is_page', 'parent', 'publish_date', 'open_in_new_tab', 'order')
    list_filter = ('category', 'is_page', 'open_in_new_tab', 'publish_date')
    list_editable = ('order', 'open_in_new_tab')
    search_fields = ('title', 'url', 'document', 'description')
    inlines = [SubQuickLinkInline]
    fields = ('title', 'description', 'url', 'document', 'server_file_path', 'category', 'icon', 'is_page', 'parent', 'publish_date', 'order', 'open_in_new_tab')

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.resolver_match and request.resolver_match.url_name == f'{self.opts.app_label}_{self.opts.model_name}_changelist':
            return qs.filter(parent__isnull=True)
        return qs



