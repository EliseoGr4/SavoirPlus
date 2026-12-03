from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .models import Notification


@login_required
def notification_list(request):
    qs = Notification.objects.filter(user=request.user)
    page = Paginator(qs, 20).get_page(request.GET.get("page"))
    page.elided = page.paginator.get_elided_page_range(page.number)
    layout = "layouts/admin.html" if request.user.is_admin_role else "layouts/learner.html"
    return render(request, "activity/notifications.html", {"page": page, "layout": layout, "nav": "", "section": ""})


@login_required
def open_notification(request, pk):
    notif = get_object_or_404(Notification, pk=pk, user=request.user)
    if notif.read_at is None:
        notif.read_at = timezone.now()
        notif.save(update_fields=["read_at"])
    target = notif.url if notif.url and url_has_allowed_host_and_scheme(notif.url, allowed_hosts={request.get_host()}) else None
    return redirect(target or "activity:list")


@login_required
@require_POST
def read_all(request):
    Notification.objects.filter(user=request.user, read_at__isnull=True).update(read_at=timezone.now())
    nxt = request.POST.get("next", "")
    if not url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}):
        nxt = None
    return redirect(nxt or "activity:list")
