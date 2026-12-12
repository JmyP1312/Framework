from django.urls import path

from . import views


urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("users/register/", views.UserRegistrationView.as_view(), name="user_register"),
    path("claims/", views.BookingListView.as_view(), name="claim_list"),
    path("claims/new/", views.claim_create, name="claim_create"),
    path(
        "claims/<str:claim_id>/",
        views.claim_detail,
        name="claim_detail",
    ),
    path(
        "claims/<str:claim_id>/status/",
        views.claim_update_status,
        name="claim_update_status",
    ),
]
