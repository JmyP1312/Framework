import uuid
from datetime import date

from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.db.models import CharField, Func, Q
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView, TemplateView

from .forms import ClaimCreateForm, ClaimStatusForm
from .models import CLAIM_STATUSES, POLICY_TYPES, InsuranceClaim, InsuranceClaimRecord
from .storage import (
    get_claim,
    get_claim_statistics,
    get_claims,
    save_claim,
    update_claim_status,
)
from db.database import connect_db


class SQLiteCaseFold(Func):
    function = "CASEFOLD"
    output_field = CharField()


class HomeView(TemplateView):
    template_name = "claims/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        claims = get_claims()
        context.update(
            {
                "counts": get_claim_statistics(),
                "recent_claims": sorted(
                    claims, key=lambda claim: claim.created_at, reverse=True
                )[:5],
            }
        )
        return context


class UserRegistrationView(CreateView):
    form_class = UserCreationForm
    template_name = "users/register.html"
    success_url = reverse_lazy("home")


class BookingListView(ListView):
    model = InsuranceClaimRecord
    template_name = "claims/claim_list.html"
    context_object_name = "claims"

    def get_queryset(self):
        connection = connect_db()
        connection.close()

        self.status_filter = self.request.GET.get("status", "")
        self.search = self.request.GET.get("q", "").strip()
        if self.status_filter not in dict(CLAIM_STATUSES):
            self.status_filter = ""
        queryset = super().get_queryset().using("claims").order_by("-created_at")
        if self.status_filter:
            queryset = queryset.filter(status=self.status_filter)
        if self.search:
            search_term = self.search.casefold()
            search_query = (
                Q(_folded_id__contains=search_term)
                | Q(_folded_claimant__contains=search_term)
                | Q(_folded_address__contains=search_term)
            )
            matching_policy_types = [
                code
                for code, label in POLICY_TYPES
                if search_term in label.casefold()
            ]
            if matching_policy_types:
                search_query |= Q(policy_type__in=matching_policy_types)
            queryset = queryset.annotate(
                _folded_id=SQLiteCaseFold("id"),
                _folded_claimant=SQLiteCaseFold("claimant"),
                _folded_address=SQLiteCaseFold("incident_address"),
            ).filter(search_query)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "status_filter": self.status_filter,
                "search": self.search,
                "statuses": CLAIM_STATUSES,
            }
        )
        return context


def claim_create(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        form = ClaimCreateForm(request.POST)
        if form.is_valid():
            claim = InsuranceClaim(
                id="CLM-{}-{}".format(date.today().year, uuid.uuid4().hex[:8].upper()),
                claimant=form.cleaned_data["claimant"],
                phone=form.cleaned_data["phone"],
                email=form.cleaned_data["email"],
                policy_type=form.cleaned_data["policy_type"],
                incident_date=form.cleaned_data["incident_date"].isoformat(),
                incident_address=form.cleaned_data["incident_address"],
                description=form.cleaned_data["description"],
                status="new",
                created_at=timezone.localtime().isoformat(timespec="minutes"),
            )
            save_claim(claim)
            messages.success(request, "Заявка создана. Сохраните её номер для отслеживания.")
            return redirect("claim_detail", claim_id=claim.id)
    else:
        form = ClaimCreateForm()
    return render(request, "claims/claim_form.html", {"form": form})


def claim_detail(request: HttpRequest, claim_id: str) -> HttpResponse:
    claim = get_claim(claim_id)
    if claim is None:
        raise Http404("Страховая заявка не найдена.")
    status_form = ClaimStatusForm(initial={"status": claim.status})
    return render(
        request,
        "claims/claim_detail.html",
        {"claim": claim, "status_form": status_form},
    )


def claim_update_status(request: HttpRequest, claim_id: str) -> HttpResponse:
    if request.method != "POST":
        raise Http404("Страница не найдена.")
    form = ClaimStatusForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Не удалось изменить статус заявки.")
        return redirect("claim_detail", claim_id=claim_id)
    claim = update_claim_status(claim_id, form.cleaned_data["status"])
    if claim is None:
        raise Http404("Страховая заявка не найдена.")
    messages.success(request, "Статус заявки обновлён.")
    return redirect("claim_detail", claim_id=claim.id)


def page_not_found(request: HttpRequest, exception: Exception) -> HttpResponse:
    return render(request, "404.html", status=404)
