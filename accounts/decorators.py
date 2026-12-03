from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.urls import reverse


def admin_required(view):
    """Réserve une vue aux administrateurs connectés (connexion administrateur sinon, 403 pour un apprenant)."""

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path(), reverse("accounts:admin_login"))
        if not request.user.is_admin_role:
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return wrapper
