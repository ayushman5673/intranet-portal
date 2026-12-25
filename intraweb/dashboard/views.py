from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, FileResponse, Http404
from django.db.models import Q
from django.utils import timezone
from django.views.decorators.cache import never_cache
from datetime import date
from .models import Notice, ResourceCategory, Resource, QuickLink

@never_cache
def home(request):
    """Renders the main intranet home dashboard page."""
    today = timezone.now().date()
    
    # Fetch active, non-expired notices (pinned first, then chronological)
    active_notices_qs = Notice.objects.filter(
        Q(expiry_date__isnull=True) | Q(expiry_date__gte=today)
    )
    pinned_notices = active_notices_qs.filter(is_pinned=True).order_by('-publish_date')
    recent_notices = active_notices_qs.filter(is_pinned=False).order_by('-publish_date')[:8]
    
    # Fetch resources (only non-archived for homepage)
    from django.db.models import Prefetch
    categories_qs = ResourceCategory.objects.exclude(slug__in=['holiday', 'cug-numbers']).prefetch_related(
        Prefetch('resources', queryset=Resource.objects.filter(is_archived=False, parent__isnull=True).order_by('order', '-publish_date', '-uploaded_at'))
    )
    slug_order = [
        'policies-schemes',
        'employment-promotions',
        'forms',
        'rules-circulars',
        'guidelines',
        'documents',
        'downloads',
        'miscellaneous-information',
        'ict-forms-and-documents'
    ]
    categories = sorted(categories_qs, key=lambda c: slug_order.index(c.slug) if c.slug in slug_order else 999)
    resources = Resource.objects.filter(is_archived=False)
    
    # Stats counters for dashboard info cards
    stats = {
        'active_notices_count': active_notices_qs.count(),
        'resources_count': resources.count(),
        'quicklinks_count': QuickLink.objects.count(),
    }
    
    context = {
        'pinned_notices': pinned_notices,
        'recent_notices': recent_notices,
        'categories': categories,
        'resources': resources,
        'stats': stats,
    }
    return render(request, 'dashboard/home.html', context)


@never_cache
def notice_list(request):
    """Renders active bulletins of notices, circulars, and tenders."""
    from django.core.paginator import Paginator
    from django.utils import timezone
    today = timezone.now().date()
    
    # Active unexpired notices only for public website
    notices = Notice.objects.filter(
        Q(expiry_date__isnull=True) | Q(expiry_date__gte=today)
    )
    
    category_filter = request.GET.get('category', '').strip()
    if category_filter:
        notices = notices.filter(category=category_filter)
        
    search_query = request.GET.get('search', '').strip()
    if search_query:
        notices = notices.filter(
            Q(title__icontains=search_query) |
            Q(notice_no__icontains=search_query) |
            Q(content__icontains=search_query)
        )
        
    paginator = Paginator(notices, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'selected_category': category_filter,
        'search_query': search_query,
        'category_choices': Notice.CATEGORY_CHOICES,
    }
    return render(request, 'notices/notice_list.html', context)


@never_cache
def notice_detail(request, pk):
    """Renders detailed content for a single notice or circular."""
    notice = get_object_or_404(Notice, pk=pk)
    if notice.file or notice.external_url:
        return redirect(notice.url)
    return render(request, 'notices/notice_detail.html', {'notice': notice})


class DummyCategory:
    def __init__(self, name="Holiday List", slug="holiday"):
        self.name = name
        self.slug = slug

class QuickLinkResourceWrapper:
    def __init__(self, quicklink):
        self.id = quicklink.id
        self.title = quicklink.title
        self.description = quicklink.description
        self.is_page = quicklink.is_page
        self.file_primary = quicklink.document
        self.file_secondary = None
        self.url = quicklink.url
        self.publish_date = quicklink.publish_date
        self.order = quicklink.order
        self.resource_type = 'OTHER'
        self.download_count = 0
        self.is_archived = False
        self.category = DummyCategory()

    @property
    def file_extension(self):
        import os
        if not self.file_primary:
            return ""
        _, ext = os.path.splitext(self.file_primary.name)
        return ext.lower().replace('.', '')

    @property
    def show_new_badge(self):
        return False

    def get_resource_type_display(self):
        return 'Other'

@never_cache
def resource_list(request):
    """Renders the searchable, filterable repository of documents, forms, and policies."""
    show_archive = request.GET.get('archive', '').strip() == '1' and request.user.is_authenticated and request.user.is_staff
    
    resource_type = request.GET.get('type', '').strip()
    category_slug = request.GET.get('category', '').strip().lower()
    search_query = request.GET.get('search', '').strip()
    
    if show_archive:
        resources = Resource.objects.filter(is_archived=True)
    else:
        resources = Resource.objects.filter(is_archived=False)
        
    if resource_type:
        resources = resources.filter(resource_type=resource_type)
        
    if category_slug:
        if category_slug == 'holiday':
            resources = resources.filter(category__slug__icontains='holiday')
        else:
            resources = resources.filter(category__slug__iexact=category_slug)
        
    if search_query:
        resources = resources.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    else:
        resources = resources.filter(parent__isnull=True)
        
    if show_archive:
        resources = resources.order_by('-archived_at')
    else:
        resources = resources.order_by('order', '-publish_date', '-uploaded_at')
        
    resources = list(resources)
    if not show_archive and category_slug == 'holiday':
        holiday_quicklink = QuickLink.objects.filter(title__icontains='holiday', is_page=True).first()
        if holiday_quicklink:
            extra_links = holiday_quicklink.sub_links.all()
            for l in extra_links:
                resources.append(QuickLinkResourceWrapper(l))
                
    from django.db.models import Prefetch
    categories = ResourceCategory.objects.prefetch_related(
        Prefetch('resources', queryset=Resource.objects.filter(is_archived=show_archive, parent__isnull=True).order_by('order', '-publish_date', '-uploaded_at'))
    )
        
    context = {
        'resources': resources,
        'categories': categories,
        'selected_type': resource_type,
        'selected_category_slug': category_slug,
        'search_query': search_query,
        'type_choices': Resource.TYPE_CHOICES,
        'show_archive': show_archive,
    }
    return render(request, 'resources/resource_list.html', context)


@never_cache
def download_resource(request, pk):
    """Increments the download counter and serves the requested file (primary or secondary) as an attachment."""
    is_notice = request.GET.get('type') == 'notice'
    
    if is_notice:
        obj = get_object_or_404(Notice, pk=pk)
        file_to_serve = obj.file
    else:
        try:
            obj = get_object_or_404(Resource, pk=pk)
            obj.download_count += 1
            obj.save(update_fields=['download_count'])
            
            if obj.url:
                return redirect(obj.url)
                
            requested_file = request.GET.get('file')
            if requested_file == 'secondary' and obj.file_secondary:
                file_to_serve = obj.file_secondary
            else:
                file_to_serve = obj.file_primary
        except Http404:
            # Fallback to QuickLink lookup
            qlink = get_object_or_404(QuickLink, pk=pk)
            if qlink.document:
                return redirect(qlink.document.url)
            return redirect(qlink.url or '#')
            
    if not file_to_serve:
        raise Http404("File not found on storage server")
        
    try:
        response = FileResponse(file_to_serve.open(), as_attachment=False)
        import os
        filename = os.path.basename(file_to_serve.name)
        response['Content-Disposition'] = f'inline; filename="{filename}"'
        return response
    except Exception:
        return redirect(file_to_serve.url)


@never_cache
def global_search_api(request):
    """API endpoint providing live global search across notices and resources."""
    query = request.GET.get('q', '').strip()
    results = []
    
    if len(query) >= 2:
        notices = Notice.objects.filter(
            Q(title__icontains=query) | Q(notice_no__icontains=query) | Q(content__icontains=query)
        )[:5]
        for notice in notices:
            results.append({
                'title': notice.title,
                'type': 'Notice',
                'url': f'/notices/{notice.id}/',
                'subtext': f"No: {notice.notice_no}" if notice.notice_no else "General Notice"
            })
            
        resources = Resource.objects.filter(
            Q(title__icontains=query) | Q(description__icontains=query)
        )[:5]
        for res in resources:
            results.append({
                'title': res.title,
                'type': res.get_resource_type_display(),
                'url': f'/resources/download/{res.id}/',
                'subtext': f"Category: {res.category.name if res.category else 'General'}"
            })
            
    return JsonResponse({'results': results})


def logout_view(request):
    """Logs out the user and redirects to the home page."""
    from django.contrib.auth import logout as auth_logout
    auth_logout(request)
    return redirect('/')


from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required

@login_required
@require_POST
def archive_resource(request, pk):
    """Toggles or sets resource archiving state via AJAX request."""
    if not request.user.is_staff:
        return JsonResponse({'success': False, 'error': 'Permission denied'}, status=403)
    resource = get_object_or_404(Resource, pk=pk)
    
    # Check if a specific action was passed, otherwise toggle
    from django.utils import timezone
    action = request.POST.get('action') or request.GET.get('action')
    if action == 'restore':
        resource.is_archived = False
        resource.archived_at = None
    elif action == 'archive':
        resource.is_archived = True
        resource.archived_at = timezone.now()
    else:
        resource.is_archived = not resource.is_archived
        resource.archived_at = timezone.now() if resource.is_archived else None
        
    resource.save(update_fields=['is_archived', 'archived_at'])
    return JsonResponse({'success': True, 'is_archived': resource.is_archived})


def disclaimer(request):
    """Renders the intranet disclaimer page."""
    return render(request, 'dashboard/disclaimer.html')


class WrappedDocument:
    def __init__(self, resource_id, file_name):
        self.url = f"/resources/download/{resource_id}/?file=primary"
        self.name = file_name

class ResourceQuickLinkWrapper:
    def __init__(self, resource):
        self.resource = resource
        self.id = resource.id
        self.title = resource.title
        self.description = resource.description
        self.is_page = resource.is_page
        self.document = WrappedDocument(resource.id, resource.file_primary.name if resource.file_primary else "document.pdf")
        self.publish_date = resource.publish_date
        self.open_in_new_tab = True
        self.icon = "fa-calendar-days"
        
    @property
    def get_url(self):
        return f"/resources/download/{self.resource.id}/?file=primary"

@never_cache
def quicklink_detail(request, pk):
    """Renders detailed list of documents/links for a QuickLink folder page."""
    quicklink = get_object_or_404(QuickLink, pk=pk)
    if not quicklink.is_page:
        return redirect(quicklink.get_url)
    
    sub_links = list(quicklink.sub_links.all().order_by('order', 'title'))
    if 'holiday' in quicklink.title.lower():
        holiday_resources = Resource.objects.filter(category__slug__icontains='holiday', is_archived=False, parent__isnull=True).order_by('order', '-publish_date')
        for res in holiday_resources:
            sub_links.append(ResourceQuickLinkWrapper(res))
            
    # Resolve hierarchical parent lineage
    parents = []
    curr = quicklink.parent
    while curr is not None:
        parents.insert(0, curr)
        curr = curr.parent

    context = {
        'quicklink': quicklink,
        'sub_links': sub_links,
        'parents': parents,
    }
    return render(request, 'dashboard/quicklink_detail.html', context)
