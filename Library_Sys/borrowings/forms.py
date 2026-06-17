from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone

class BorrowingDurationForm(forms.Form):
    duration_choices=[
        ("","Select Duration"),
        ("7","7 days"),
        ("14","14 days"),
        ("30","30 days"),
    ]
    duration=forms.ChoiceField(
        choices=duration_choices,
        required=False
    )
    custom_due_date=forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"type":"date"})
    )
    
    def clean(self):
        cleaned_data=super().clean()
        duration=cleaned_data.get("duration")
        custom_due_date=cleaned_data.get("custom_due_date")
        if not duration and not custom_due_date:
            raise ValidationError(
                "Please select duration or custom date"
            )
        if (custom_due_date and  custom_due_date < timezone.now().date()):
            raise ValidationError(
                "Due date cannot be in the past"
            )
        return cleaned_data