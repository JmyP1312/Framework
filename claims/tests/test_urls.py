from django.urls import reverse


def test_main_claim_routes_resolve():
    assert reverse("home") == "/"
    assert reverse("user_register") == "/users/register/"
    assert reverse("claim_list") == "/claims/"
    assert reverse("claim_create") == "/claims/new/"
    assert reverse("claim_detail", args=["CLM-1"]) == "/claims/CLM-1/"
