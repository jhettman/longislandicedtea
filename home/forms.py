from django import forms

from .models import Photo, Tag


class PhotoUploadForm(forms.ModelForm):
    tags = forms.CharField(
        required=False,
        help_text="Comma-separated tags, e.g. beach, sunset, family",
        widget=forms.TextInput(attrs={"placeholder": "beach, sunset, family"}),
    )

    class Meta:
        model = Photo
        fields = ["title", "image", "tags"]

    def save(self, commit=True):
        photo = super().save(commit=commit)

        def sync_tags():
            names = [t.strip() for t in self.cleaned_data["tags"].split(",") if t.strip()]
            tags = [Tag.objects.get_or_create(name=name)[0] for name in names]
            photo.tags.set(tags)

        if commit:
            sync_tags()
        else:
            self.save_m2m = sync_tags

        return photo
