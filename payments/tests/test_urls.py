from django.urls import reverse


def test_payment_list_url():
    assert reverse("payments:payment_list") == "/payments/"
