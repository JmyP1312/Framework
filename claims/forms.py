from django import forms

from .models import CLAIM_STATUSES, POLICY_TYPES


class ClaimCreateForm(forms.Form):
    claimant = forms.CharField(
        label="ФИО заявителя",
        max_length=120,
        widget=forms.TextInput(attrs={"placeholder": "Иванов Иван Иванович"}),
    )
    phone = forms.CharField(
        label="Телефон",
        max_length=30,
        widget=forms.TextInput(attrs={"placeholder": "+7 (999) 123-45-67"}),
    )
    email = forms.EmailField(
        label="Электронная почта",
        max_length=254,
        widget=forms.EmailInput(attrs={"placeholder": "name@example.ru"}),
    )
    policy_type = forms.ChoiceField(label="Вид страхования", choices=POLICY_TYPES)
    incident_date = forms.DateField(
        label="Дата происшествия",
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    incident_address = forms.CharField(
        label="Адрес происшествия",
        max_length=240,
        widget=forms.TextInput(attrs={"placeholder": "Город, улица, дом"}),
    )
    description = forms.CharField(
        label="Описание ситуации",
        max_length=2000,
        widget=forms.Textarea(
            attrs={
                "rows": 5,
                "placeholder": "Кратко опишите, что произошло",
            }
        ),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = (
                "form-select"
                if isinstance(field.widget, forms.Select)
                else "form-control"
            )


class ClaimStatusForm(forms.Form):
    status = forms.ChoiceField(label="Статус заявки", choices=CLAIM_STATUSES)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["status"].widget.attrs["class"] = "form-select"
