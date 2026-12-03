import json

from django.conf import settings
from django.contrib import messages as flash
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import gettext as _
from django.utils.translation import gettext_noop as N_
from django.views.decorators.http import require_POST

from activity import services as activity
from activity.models import Notification
from catalog.models import Course
from learning.models import QuizAttempt

from . import services
from .markdown import render as render_md
from .models import Conversation, Message

EXAMPLES = [
    N_("Explique-moi la notion principale de ce cours simplement."),
    N_("Donne-moi un exemple concret."),
    N_("Résume ce cours en 5 points."),
    N_("Quelles erreurs fréquentes faut-il éviter ?"),
]


def _source_links(sources):
    links = {}
    for s in sources:
        url = reverse("catalog:course", args=[s["course"]])
        if s["source"] == "cours" and s.get("page"):
            url += f"?onglet=cours&page={s['page']}"
        elif s["source"] == "resume":
            url += "?onglet=resume"
        links[s["n"]] = url
        s["url"] = url
    return links


def serialize(message):
    sources = json.loads(message.sources) if message.sources else []
    links = _source_links(sources)
    html = render_md(message.content, links) if message.role == Message.Role.ASSISTANT else None
    return {"id": message.pk, "role": message.role, "content": message.content, "html": str(html) if html else None,
            "sources": sources, "flagged": message.flagged}


def _course_for(user, raw):
    try:
        course_id = int(raw)
    except (TypeError, ValueError):
        return None
    qs = Course.objects.select_related("subject")
    if not user.is_admin_role:
        qs = qs.filter(status=Course.Status.PUBLISHED)
    return qs.filter(pk=course_id).first()


@login_required
def home(request):
    """Page Assistant : conversations, fil de discussion, contexte."""
    user = request.user
    conversations = list(user.conversations.select_related("course")[:30])
    current = None
    if request.GET.get("c"):
        current = next((c for c in conversations if str(c.pk) == request.GET["c"]), None)
    elif conversations and not request.GET.get("nouvelle") and not request.GET.get("cours"):
        current = conversations[0]
    course = current.course if current else _course_for(user, request.GET.get("cours"))
    if course is None and current is None:
        last = QuizAttempt.objects.filter(user=user, submitted_at__isnull=False).select_related("quiz__course__subject").order_by("-submitted_at").first()
        course = last.quiz.course if last and last.quiz.course.is_published else None
    last_attempt = None
    if course:
        last_attempt = QuizAttempt.objects.filter(user=user, quiz__course=course, submitted_at__isnull=False, mode="full").select_related("quiz").order_by("-submitted_at").first()
        if last_attempt:
            from learning import services as learning

            last_attempt.total = learning.quiz_total_points(last_attempt.quiz_id)
    thread = [serialize(m) for m in current.messages.all()] if current else []
    return render(
        request,
        "assistant/home.html",
        {
            "nav": "assistant",
            "conversations": conversations,
            "current": current,
            "course": course,
            "last_attempt": last_attempt,
            "thread": thread,
            "examples": [_(e) for e in EXAMPLES],
            "quota_left": services.quota_left(user),
            "provider": services.provider_name(),
            "courses": Course.objects.filter(status=Course.Status.PUBLISHED).select_related("subject").order_by("subject__name", "title"),
        },
    )


@login_required
@require_POST
def send(request):
    """Envoie une question ; répond en JSON (appel JavaScript) ou redirige (formulaire classique)."""
    user = request.user
    ajax = request.headers.get("X-Requested-With") == "XMLHttpRequest"
    text = (request.POST.get("message") or "").strip()

    def fail(msg, status=400, conversation=None):
        if ajax:
            return JsonResponse({"ok": False, "error": msg, "conversation": conversation.pk if conversation else None}, status=status)
        flash.error(request, msg)
        return redirect(f"{reverse('assistant:home')}?c={conversation.pk}" if conversation else reverse("assistant:home"))

    conversation = None
    if request.POST.get("conversation"):
        conversation = get_object_or_404(Conversation, pk=request.POST["conversation"], user=user)
    if not text:
        return fail(_("Écrivez votre question."), conversation=conversation)
    if len(text) > settings.AI_MAX_QUESTION_CHARS:
        return fail(_("Votre question est trop longue (%(n)s caractères maximum).") % {"n": settings.AI_MAX_QUESTION_CHARS}, conversation=conversation)
    left = services.quota_left(user)
    if left is not None and left <= 0:
        return fail(_("Vous avez atteint la limite de questions pour aujourd’hui. Revenez demain !"), status=429, conversation=conversation)
    if conversation is None:
        conversation = Conversation.objects.create(
            user=user, course=_course_for(user, request.POST.get("course")), title=text[:80]
        )
    user_message = Message.objects.create(conversation=conversation, role=Message.Role.USER, content=text)
    if services.is_blocked(text):
        user_message.flagged = True
        user_message.save(update_fields=["flagged"])
        reply = Message.objects.create(
            conversation=conversation, role=Message.Role.ASSISTANT, provider="filtre", flagged=True,
            content=_("Je suis là pour vous aider à comprendre vos cours : posez-moi une question sur une notion, un exemple ou une correction."),
        )
    else:
        try:
            reply, _passages = services.answer(user, conversation, text)
        except services.AssistantError as exc:
            conversation.save(update_fields=["updated_at"])
            return fail(str(exc), status=502, conversation=conversation)
        if user.notify_assistant and not ajax:
            activity.notify(user, Notification.Kind.ASSISTANT, _("L’assistant vous a répondu"), conversation.title,
                            f"{reverse('assistant:home')}?c={conversation.pk}", email=False)
    conversation.save(update_fields=["updated_at"])
    if ajax:
        return JsonResponse({
            "ok": True,
            "conversation": conversation.pk,
            "title": conversation.title,
            "url": f"{reverse('assistant:home')}?c={conversation.pk}",
            "message": serialize(reply),
            "quota_left": services.quota_left(user),
        })
    return redirect(f"{reverse('assistant:home')}?c={conversation.pk}#fin")


@login_required
@require_POST
def delete(request, pk):
    get_object_or_404(Conversation, pk=pk, user=request.user).delete()
    flash.success(request, _("Conversation supprimée."))
    return redirect(f"{reverse('assistant:home')}?nouvelle=1")
