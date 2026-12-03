from django.contrib import admin

from .models import Certification, Choice, Progress, Question, QuestionImport, Quiz, QuizAttempt


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 0


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("statement", "quiz", "points")
    inlines = [ChoiceInline]


admin.site.register(Quiz)
admin.site.register(QuestionImport)
admin.site.register(QuizAttempt)
admin.site.register(Progress)
admin.site.register(Certification)

from .models import CourseReading, CourseReview  # noqa: E402


@admin.register(CourseReview)
class CourseReviewAdmin(admin.ModelAdmin):
    list_display = ("course", "user", "rating", "updated_at")
    list_filter = ("rating",)


admin.site.register(CourseReading)
