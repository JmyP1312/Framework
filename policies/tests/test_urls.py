from django.urls import reverse


def test_policy_list_url():
    assert reverse("policies:policy_list") == "/policies/"
