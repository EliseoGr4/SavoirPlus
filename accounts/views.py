import hashlib

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, update_session_auth_hash
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required
from django.contrib.auth.tokens import default_token_generator
from django.core.cache import cache
from django.shortcuts import redirect, render
from django.urls import reverse, reverse_lazy
from django.utils import timezone, translation
from django.utils.encoding import force_str
from django.utils.http import url_has_allowed_host_and_scheme, urlsafe_base64_decode
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from activity import services as activity
from activity.models import ActivityLog

from .forms import (ActivationForm, AdminLoginForm, LanguageForm, LoginForm, NotificationPrefsForm,
                    ProfileForm, RegisterForm, SavoirPasswordChangeForm)
from .models import User


def home_url_for(user):
    return reverse("backoffice:dashboard") if user.is_admin_role else reverse("learning:dashboard")


def activate_language(response, request, code):
    """Applique une langue à la requête courante et la mémorise dans le cookie."""
    if code not in dict(settings.LANGUAGES):
        return response
    translation.activate(code)
    response.set_cookie(
        settings.LANGUAGE_COOKIE_NAME, code, max_age=settings.LANGUAGE_COOKIE_AGE, samesite="Lax",
        secure=getattr(settings, "SESSION_COOKIE_SECURE", False),
    )
    return response


def _client_ip(request):
    if getattr(settings, "BEHIND_PROXY", False) or getattr(settings, "SECURE_PROXY_SSL_HEADER", None):
        forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
        if forwarded:
            return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "")


def _login_keys(request):
    ip = _client_ip(request)
    username = (request.POST.get("username") or "").strip().lower()
    acct_hash = hashlib.sha256(f"{ip}:{username}".encode("utf-8")).hexdigest()
    ip_hash = hashlib.sha256(ip.encode("utf-8")).hexdigest()
    return f"login_fail:acct:{acct_hash}", f"login_fail:ip:{ip_hash}"


def _is_login_locked(request):
    max_attempts = getattr(settings, "LOGIN_MAX_ATTEMPTS", 5)
    if max_attempts <= 0:
        return False
    acct_key, ip_key = _login_keys(request)
    return cache.get(acct_key, 0) >= max_attempts or cache.get(ip_key, 0) >= max_attempts * 3


def _record_login_failure(request):
    max_attempts = getattr(settings, "LOGIN_MAX_ATTEMPTS", 5)
    if max_attempts <= 0:
        return
    timeout = getattr(settings, "LOGIN_LOCKOUT_SECONDS", 900)
    for key in _login_keys(request):
        if cache.get(key) is None:
            cache.add(key, 0, timeout=timeout)
        try:
            cache.incr(key)
        except ValueError:
            cache.set(key, 1, timeout=timeout)


def _clear_login_failures(request):
    acct_key, _ip_key = _login_keys(request)
    cache.delete(acct_key)


class SavoirLoginView(auth_views.LoginView):
    """Connexion apprenant (les administrateurs peuvent aussi l'utiliser)."""

    template_name = "accounts/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True
    admin_mode = False

    def post(self, request, *args, **kwargs):
        if _is_login_locked(request):
            form = self.get_form()
            minutes = max(1, (getattr(settings, "LOGIN_LOCKOUT_SECONDS", 900) + 59) // 60)
            form.add_error(
                None,
                _("Trop de tentatives de connexion échouées. Réessayez dans %(m)s minute(s).") % {"m": minutes},
            )
            return self.render_to_response(self.get_context_data(form=form), status=429)
        return super().post(request, *args, **kwargs)

    def get_default_redirect_url(self):
        return home_url_for(self.request.user)

    def form_invalid(self, form):
        _record_login_failure(self.request)
        return super().form_invalid(form)

    def form_valid(self, form):
        _clear_login_failures(self.request)
        response = super().form_valid(form)
        user = form.get_user()
        if form.cleaned_data.get("remember"):
            self.request.session.set_expiry(settings.REMEMBER_ME_DAYS * 24 * 3600)
        else:
            self.request.session.set_expiry(0)
        if self.admin_mode:
            activity.log(user, ActivityLog.Kind.LOGIN_ADMIN, user.full_name, self.request.META.get("REMOTE_ADDR", ""))
        messages.success(self.request, _("Connexion réussie. Bienvenue, %(name)s !") % {"name": user.first_name})
        return activate_language(response, self.request, user.language)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["admin_mode"] = self.admin_mode
        return ctx


class AdminLoginView(SavoirLoginView):
    template_name = "accounts/login.html"
    authentication_form = AdminLoginForm
    admin_mode = True

    def get_default_redirect_url(self):
        return reverse("backoffice:dashboard")


def register(request):
    if request.user.is_authenticated:
        return redirect(home_url_for(request.user))
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save(commit=False)
        user.language = translation.get_language()[:2] if translation.get_language() else "fr"
        user.save()
        login(request, user, backend="django.contrib.auth.backends.ModelBackend")
        activity.log(user, ActivityLog.Kind.NEW_LEARNER, user.full_name, user.email)
        messages.success(request, _("Bienvenue sur Savoir+, %(name)s !") % {"name": user.first_name})
        return redirect(home_url_for(user))
    return render(request, "accounts/register.html", {"form": form})


# --- Mot de passe oublié (réinitialisation par e-mail) -----------------------
class PasswordResetView(auth_views.PasswordResetView):
    template_name = "accounts/password_reset.html"
    email_template_name = "accounts/email/password_reset.txt"
    subject_template_name = "accounts/email/password_reset_subject.txt"
    success_url = reverse_lazy("accounts:password_reset_done")

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields["email"].label = _("Adresse e-mail")
        return form

    def form_valid(self, form):
        # Le lien des e-mails pointe vers SITE_URL (adresse publique), pas vers l'hôte de la requête.
        self.extra_email_context = {"site_url": settings.SITE_URL, "site_name": settings.SITE_NAME}
        return super().form_valid(form)


class PasswordResetDoneView(auth_views.PasswordResetDoneView):
    template_name = "accounts/password_reset_done.html"


class PasswordResetConfirmView(auth_views.PasswordResetConfirmView):
    template_name = "accounts/password_reset_confirm.html"
    success_url = reverse_lazy("accounts:password_reset_complete")


class PasswordResetCompleteView(auth_views.PasswordResetCompleteView):
    template_name = "accounts/password_reset_complete.html"


# --- Invitation : activation du compte -----------------------------------------
def activate(request, uidb64, token):
    try:
        user = User.objects.get(pk=force_str(urlsafe_base64_decode(uidb64)))
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None
    valid = user is not None and user.invited_at is not None and default_token_generator.check_token(user, token)
    form = ActivationForm(user, request.POST or None) if valid else None
    if valid and request.method == "POST" and form.is_valid():
        form.save()
        user.set_active(True)
        user.terms_accepted_at = timezone.now()
        user.save(update_fields=["is_active", "deactivated_at", "terms_accepted_at"])
        login(request, user, backend="django.contrib.auth.backends.ModelBackend")
        messages.success(request, _("Votre compte est activé. Bienvenue, %(name)s !") % {"name": user.first_name})
        return redirect(home_url_for(user))
    return render(request, "accounts/activate.html", {"form": form, "valid": valid, "invited": user if valid else None})


# --- Profil, notifications, paramètres ------------------------------------------
@login_required
def profile(request):
    user = request.user
    tab = request.GET.get("onglet", "informations")
    profile_form = ProfileForm(instance=user)
    prefs_form = NotificationPrefsForm(instance=user)
    password_form = SavoirPasswordChangeForm(user)
    language_form = LanguageForm(instance=user)
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "profile":
            tab = "informations"
            profile_form = ProfileForm(request.POST, request.FILES, instance=user)
            if profile_form.is_valid():
                profile_form.save()
                messages.success(request, _("Vos modifications ont été enregistrées."))
                return redirect(f"{reverse('accounts:profile')}?onglet=informations")
        elif action == "notifications":
            prefs_form = NotificationPrefsForm(request.POST, instance=user)
            if prefs_form.is_valid():
                prefs_form.save()
                messages.success(request, _("Vos préférences de notifications ont été enregistrées."))
                return redirect(f"{reverse('accounts:profile')}?onglet=notifications")
            tab = "notifications"
        elif action == "password":
            password_form = SavoirPasswordChangeForm(user, request.POST)
            tab = "parametres"
            if password_form.is_valid():
                password_form.save()
                update_session_auth_hash(request, password_form.user)
                messages.success(request, _("Votre mot de passe a été modifié."))
                return redirect(f"{reverse('accounts:profile')}?onglet=parametres")
        elif action == "language":
            language_form = LanguageForm(request.POST, instance=user)
            tab = "parametres"
            if language_form.is_valid():
                language_form.save()
                response = redirect(f"{reverse('accounts:profile')}?onglet=parametres")
                activate_language(response, request, user.language)
                messages.success(request, _("Langue enregistrée."))
                return response
    layout = "layouts/admin.html" if user.is_admin_role else "layouts/learner.html"
    return render(
        request,
        "accounts/profile.html",
        {
            "nav": "profile",
            "section": "account",
            "layout": layout,
            "tab": tab,
            "profile_form": profile_form,
            "prefs_form": prefs_form,
            "password_form": password_form,
            "language_form": language_form,
        },
    )


@require_POST
def set_language(request):
    """Sélecteur de langue (barre supérieure) : cookie + préférence du compte si connecté."""
    code = request.POST.get("language", "")
    nxt = request.POST.get("next") or "/"
    if not url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        nxt = "/"
    response = redirect(nxt)
    if code in dict(settings.LANGUAGES):
        activate_language(response, request, code)
        if request.user.is_authenticated and request.user.language != code:
            request.user.language = code
            request.user.save(update_fields=["language"])
    return response
