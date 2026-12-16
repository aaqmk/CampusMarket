from django.contrib import admin
from .models import Listing, ListingImage

class ListingImageInline(admin.TabularInline):
    model = ListingImage
    extra = 0

@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "category", "price", "deal_type", "status", "created_at")
    list_filter = ("status", "deal_type", "condition", "category")
    search_fields = ("title", "description", "user__email")
    inlines = (ListingImageInline,)

admin.site.register(ListingImage)
