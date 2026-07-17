from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import redirect, render

from .forms import PhotoUploadForm
from .models import Photo, Tag


def _can_upload(user):
    email = (user.email or "").strip().lower()
    return email in settings.PHOTO_UPLOAD_ALLOWED_EMAILS


def home(request):
    photo = Photo.objects.select_related("uploaded_by").prefetch_related("tags").order_by("?").first()
    return render(request, "home/home.html", {"photo": photo})


def gallery(request):
    photos = Photo.objects.select_related("uploaded_by").prefetch_related("tags")

    selected_tags = [t for t in request.GET.getlist("tag") if t]
    if selected_tags:
        for tag in selected_tags:
            photos = photos.filter(tags__name=tag)

    username = request.GET.get("user", "")
    if username:
        photos = photos.filter(uploaded_by__username=username)

    date_from = request.GET.get("date_from", "")
    if date_from:
        photos = photos.filter(created_at__date__gte=date_from)

    date_to = request.GET.get("date_to", "")
    if date_to:
        photos = photos.filter(created_at__date__lte=date_to)

    context = {
        "photos": photos.distinct(),
        "all_tags": Tag.objects.all(),
        "all_users": User.objects.filter(photos__isnull=False).distinct().order_by("username"),
        "selected_tags": selected_tags,
        "selected_user": username,
        "date_from": date_from,
        "date_to": date_to,
    }
    return render(request, "home/gallery.html", context)


@login_required
def upload_photo(request):
    if not _can_upload(request.user):
        messages.error(request, "Your account isn't authorized to upload photos.")
        return redirect("home:gallery")

    if request.method == "POST":
        form = PhotoUploadForm(request.POST, request.FILES)
        if form.is_valid():
            photo = form.save(commit=False)
            photo.uploaded_by = request.user
            photo.save()
            form.save_m2m()
            return redirect("home:gallery")
    else:
        form = PhotoUploadForm()
    return render(request, "home/upload.html", {"form": form})
