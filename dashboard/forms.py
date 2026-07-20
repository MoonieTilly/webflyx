from django import forms

from .models import Video, VideoLink


class VideoForm(forms.ModelForm):
    class Meta:
        model = Video
        fields = [
            "title",
            "stage",
            "notes",
            "target_date",
            "published_date",
            "youtube_video_id",
        ]
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 4}),
            "target_date": forms.DateInput(attrs={"type": "date"}),
            "published_date": forms.DateInput(attrs={"type": "date"}),
        }


class VideoLinkForm(forms.ModelForm):
    class Meta:
        model = VideoLink
        fields = ["kind", "label", "url", "done"]
