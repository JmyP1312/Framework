from django.urls import include, path


urlpatterns = [
    path("", include("claims.urls")),
    path("policies/", include("policies.urls")),
    path("payments/", include("payments.urls")),
]

handler404 = "claims.views.page_not_found"
