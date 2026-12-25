import datetime
from django.utils import timezone
from django.urls import reverse
from .models import QuickLink, Notice, Resource

class HeaderNotification:
    def __init__(self, id, title, url, category_display, date, timestamp, is_resource=False):
        self.id = id
        self.title = title
        self.url = url
        self.get_category_display = category_display
        self.publish_date = date
        self.timestamp = timestamp
        self.is_resource = is_resource

def sidebar_elements(request):
    """Provides dynamic quick links and recent notices/resource uploads to all templates."""
    try:
        today = timezone.now().date()
        
        # Fetch only top-level links for the sidebar
        links = QuickLink.objects.filter(parent__isnull=True).order_by('order', 'title')
        
        # Fetch the 3 most recent notices
        recent_notices = Notice.objects.all().order_by('-publish_date', '-created_at')[:3]
        
        # Fetch recent resources with active NEW badges
        active_resources = Resource.objects.filter(
            badge_expiry_date__gte=today,
            is_archived=False
        ).order_by('-publish_date', '-uploaded_at')[:3]
        
        combined = []
        for notice in recent_notices:
            # Notice file download URL or detail URL
            if notice.file:
                url = reverse('dashboard:download_resource', args=[notice.id]) + "?type=notice"
            else:
                url = reverse('dashboard:notice_detail', args=[notice.id])
            
            combined.append(HeaderNotification(
                id=notice.id,
                title=notice.title,
                url=url,
                category_display=notice.get_category_display(),
                date=notice.publish_date,
                timestamp=notice.created_at,
                is_resource=False
            ))

        for resource in active_resources:
            cat_slug = resource.category.slug if resource.category else ""
            if resource.is_page:
                url = f"/resources/?category={cat_slug}" if cat_slug else "/resources/"
            else:
                url = reverse('dashboard:download_resource', args=[resource.id]) + "?file=primary"
                
            category_name = resource.category.name if resource.category else "New Upload"
            res_date = resource.publish_date or resource.uploaded_at.date()
            
            combined.append(HeaderNotification(
                id=resource.id,
                title=resource.title,
                url=url,
                category_display=category_name,
                date=res_date,
                timestamp=resource.uploaded_at,
                is_resource=True
            ))

        # Sort combined notifications by publish_date and timestamp descending
        combined.sort(key=lambda x: (x.publish_date or datetime.date.min, x.timestamp or timezone.now()), reverse=True)
        
        return {
            'sidebar_systems_links': [l for l in links if l.category == 'SYSTEMS'],
            'sidebar_dept_links': [l for l in links if l.category == 'DEPARTMENTS'],
            'sidebar_utility_links': [l for l in links if l.category == 'UTILITIES'],
            'header_notifications': combined[:3],
        }
    except Exception:
        # Fallback to prevent crashes during database creation or migrations
        return {
            'sidebar_systems_links': [],
            'sidebar_dept_links': [],
            'sidebar_utility_links': [],
            'header_notifications': [],
        }
