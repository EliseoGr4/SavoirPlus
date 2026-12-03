from django.contrib import admin

from .models import Conversation, CourseChunk, Message


class MessageInline(admin.TabularInline):
    model = Message
    extra = 0
    readonly_fields = ("role", "content", "provider", "tokens_in", "tokens_out", "flagged", "created_at")


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "course", "updated_at")
    inlines = [MessageInline]


admin.site.register(CourseChunk)
