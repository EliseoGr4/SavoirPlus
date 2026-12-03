from django.contrib import admin

from .models import Branch, Course, Domain, Subject

admin.site.register(Branch)
admin.site.register(Domain)
admin.site.register(Subject)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("title", "subject", "status", "published_at", "created_by")
    list_filter = ("status", "subject__domain")
    search_fields = ("title",)
