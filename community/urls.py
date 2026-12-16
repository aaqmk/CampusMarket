from django.urls import path
from . import views
app_name = "community"
urlpatterns = [
 path("favorites/", views.favorites, name="favorites"),
 path("favorite/<int:pk>/", views.favorite_toggle, name="favorite_toggle"),
 path("chat/start/<int:pk>/", views.start_chat, name="start_chat"),
 path("chats/", views.chat_list, name="chats"),
 path("chats/<int:pk>/", views.chat_detail, name="chat"),
 path("deals/", views.deals, name="deals"),
 path("deals/create/<int:pk>/", views.create_deal, name="create_deal"),
 path("deals/<int:pk>/review/", views.review_create, name="review"),
 path("deals/<int:pk>/<str:status>/", views.deal_status, name="deal_status"),
 path("report/<int:pk>/", views.report_create, name="report"),
 path("notifications/", views.notifications, name="notifications"),
 path("profile/", views.profile, name="profile"),
]
