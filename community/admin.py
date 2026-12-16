from django.contrib import admin
from .models import Favorite, Conversation, Message, Deal, Review, Report, Notification

@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display=("user","listing","created_at")
    search_fields=("user__email","listing__title")

class MessageInline(admin.TabularInline):
    model=Message
    extra=0
    readonly_fields=("created_at",)

@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display=("listing","buyer","seller","updated_at")
    inlines=(MessageInline,)

@admin.register(Deal)
class DealAdmin(admin.ModelAdmin):
    list_display=("listing","buyer","seller","status","created_at")
    list_filter=("status",)

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display=("deal","author","recipient","rating","created_at")

@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display=("listing","author","reason","status","created_at")
    list_filter=("status",)
    list_editable=("status",)

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display=("user","text","is_read","created_at")
