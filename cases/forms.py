from io import BytesIO
from uuid import uuid4

from django import forms
from django.utils import timezone
from PIL import Image, ImageOps

from accounts.forms import style_fields
from .models import STATUS_TRANSITIONS, LostPetCase, Sighting, Status, Zone


class CaseForm(forms.ModelForm):
    photo = forms.FileField(
        required=False,
        widget=forms.FileInput(attrs={"accept": "image/jpeg,image/png,image/webp"}),
        help_text="JPEG, PNG, or WebP, up to 2 MB and 12 megapixels.",
    )
    remove_photo = forms.BooleanField(required=False)

    class Meta:
        model = LostPetCase
        fields = (
            "pet_name", "species", "breed", "color", "description", "lost_at",
            "last_known_location", "zone", "status", "photo", "remove_photo",
        )
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "lost_at": forms.DateTimeInput(
                format="%Y-%m-%dT%H:%M:%S",
                attrs={"type": "datetime-local", "step": "1"},
            ),
            "zone": forms.Select(attrs={"data-zone-picker": "true"}),
        }
        help_texts = {"lost_at": "Use Philippine time (UTC+8)."}
        error_messages = {
            "species": {"invalid_choice": "Choose Dog, Cat, or Other."},
            "lost_at": {"invalid": "Enter a valid date and time."},
            "zone": {"required": "Choose a zone.", "invalid_choice": "Choose an available zone."},
            "status": {"invalid_choice": "This case cannot change to that status."},
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            current = Status(self.instance.status)
            allowed = (current, *STATUS_TRANSITIONS[current])
            self.fields["status"].choices = [(value, value.label) for value in allowed]
        else:
            self.fields.pop("status")
        if not self.instance.photo_data:
            self.fields.pop("remove_photo")
        self.has_zones = self.fields["zone"].queryset.exists()
        style_fields(self.fields)

    def clean_lost_at(self):
        lost_at = self.cleaned_data["lost_at"]
        now = timezone.now()
        if lost_at > now:
            raise forms.ValidationError("The time lost cannot be in the future.")
        if self.instance.pk and lost_at > self.instance.created_at:
            raise forms.ValidationError("The time lost cannot be after the case was created.")
        if not self.instance.pk:
            self.instance.created_at = now
        return lost_at

    def clean_photo(self):
        uploaded = self.cleaned_data["photo"]
        if not uploaded:
            return None
        if uploaded.size > 2 * 1024 * 1024:
            raise forms.ValidationError("Choose a photo no larger than 2 MB.")
        try:
            with Image.open(uploaded, formats=("JPEG", "PNG", "WEBP")) as image:
                if image.width * image.height > 12_000_000:
                    raise forms.ValidationError("Choose a photo no larger than 12 megapixels.")
                image = ImageOps.exif_transpose(image).convert("RGB")
                image.thumbnail((1200, 1200))
                output = BytesIO()
                image.save(output, format="JPEG", quality=85)
                return output.getvalue()
        except Image.DecompressionBombError as exc:
            raise forms.ValidationError("Choose a photo no larger than 12 megapixels.") from exc
        except (OSError, SyntaxError, ValueError) as exc:
            raise forms.ValidationError("Choose a valid JPEG, PNG, or WebP photo.") from exc

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("photo") and cleaned.get("remove_photo"):
            self.add_error("remove_photo", "Choose either to replace or remove the current photo.")
        return cleaned

    def save(self, commit=True):
        case = super().save(commit=False)
        if self.cleaned_data["photo"]:
            case.photo_data = self.cleaned_data["photo"]
        elif self.cleaned_data.get("remove_photo"):
            case.photo_data = None
        if commit:
            case.save()
        return case


class CaseCreateForm(CaseForm):
    submission_key = forms.UUIDField(
        initial=uuid4,
        widget=forms.HiddenInput,
        error_messages={
            "required": "Reload the report form and try again.",
            "invalid": "Reload the report form and try again.",
        },
    )


class ZoneForm(forms.ModelForm):
    class Meta:
        model = Zone
        fields = ("zone_name",)
        error_messages = {
            "zone_name": {"required": "Enter a zone name.", "unique": "That zone name already exists."},
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        style_fields(self.fields)


class SightingForm(forms.ModelForm):
    class Meta:
        model = Sighting
        fields = ("seen_at", "location_seen", "notes")
        widgets = {
            "seen_at": forms.DateTimeInput(
                format="%Y-%m-%dT%H:%M:%S",
                attrs={"type": "datetime-local", "step": "1"},
            ),
            "location_seen": forms.TextInput(
                attrs={
                    "list": "sighting-zone-suggestions",
                    "autocomplete": "off",
                    "placeholder": "Type or choose a Metro Cebu zone / location...",
                },
            ),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }
        help_texts = {
            "seen_at": "Use Philippine time (UTC+8).",
            "location_seen": "Choose a Metro Cebu zone or type a specific street or landmark.",
        }
        error_messages = {
            "seen_at": {"required": "Enter when the pet was seen.", "invalid": "Enter a valid date and time."},
            "location_seen": {"required": "Enter where the pet was seen."},
        }

    def __init__(self, *args, case=None, **kwargs):
        self.case = case
        super().__init__(*args, **kwargs)
        style_fields(self.fields)

    def clean_seen_at(self):
        seen_at = self.cleaned_data["seen_at"]
        now = timezone.now()
        if seen_at > now:
            raise forms.ValidationError("The time seen cannot be in the future.")
        if self.case is not None and seen_at < self.case.lost_at:
            raise forms.ValidationError("The time seen cannot be earlier than when the pet was lost.")
        self.instance.created_at = now
        return seen_at
