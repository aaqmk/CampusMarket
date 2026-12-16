from django.urls import path
from . import views

app_name = "listings"
urlpatterns = [
    path("", views.listing_list, name="list"),
    path("listing/<int:pk>/", views.listing_detail, name="detail"),
    path("listing/create/", views.listing_create, name="create"),
    path("listing/<int:pk>/edit/", views.listing_edit, name="edit"),
    path("my-listings/", views.my_listings, name="my_listings"),
    path("listing/<int:pk>/status/<str:status>/", views.listing_status, name="status"),
]
