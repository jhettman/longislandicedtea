from django.conf import settings


def upload_permissions(request):
    user = getattr(request, "user", None)
    email = (getattr(user, "email", "") or "").strip().lower()
    can_upload = bool(user and user.is_authenticated and email in settings.PHOTO_UPLOAD_ALLOWED_EMAILS)
    return {"can_upload_photo": can_upload}
