from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Photo, Tag

GIF_1X1 = (
    b"GIF87a\x01\x00\x01\x00\x80\x01\x00\x00\x00\x00ccc,\x00\x00\x00\x00"
    b"\x01\x00\x01\x00\x00\x02\x02D\x01\x00;"
)


class GalleryTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="alice", password="pw12345", email="alice@example.com")
        self.other = User.objects.create_user(username="bob", password="pw12345", email="bob@example.com")
        self.beach = Tag.objects.create(name="beach")
        self.city = Tag.objects.create(name="city")

        self.photo1 = Photo.objects.create(
            title="Sunset",
            image=SimpleUploadedFile("sunset.gif", GIF_1X1, content_type="image/gif"),
            uploaded_by=self.user,
        )
        self.photo1.tags.add(self.beach)

        self.photo2 = Photo.objects.create(
            title="Skyline",
            image=SimpleUploadedFile("skyline.gif", GIF_1X1, content_type="image/gif"),
            uploaded_by=self.other,
        )
        self.photo2.tags.add(self.city)

    def test_home_shows_a_photo(self):
        response = self.client.get(reverse("home:home"))

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            b"Sunset" in response.content or b"Skyline" in response.content
        )

    def test_gallery_lists_all_photos(self):
        response = self.client.get(reverse("home:gallery"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Sunset")
        self.assertContains(response, "Skyline")

    def test_gallery_filters_by_tag(self):
        response = self.client.get(reverse("home:gallery"), {"tag": "beach"})

        self.assertContains(response, "Sunset")
        self.assertNotContains(response, "Skyline")

    def test_gallery_filters_by_user(self):
        response = self.client.get(reverse("home:gallery"), {"user": "bob"})

        self.assertContains(response, "Skyline")
        self.assertNotContains(response, "Sunset")

    def test_upload_requires_login(self):
        response = self.client.get(reverse("home:upload"))

        self.assertEqual(response.status_code, 302)

    @override_settings(PHOTO_UPLOAD_ALLOWED_EMAILS={"alice@example.com"})
    def test_whitelisted_user_can_upload_photo(self):
        self.client.login(username="alice", password="pw12345")
        image = SimpleUploadedFile("new.gif", GIF_1X1, content_type="image/gif")

        response = self.client.post(
            reverse("home:upload"),
            {"title": "New Photo", "image": image, "tags": "beach, sunny"},
        )

        self.assertEqual(response.status_code, 302)
        photo = Photo.objects.get(title="New Photo")
        self.assertEqual(photo.uploaded_by, self.user)
        self.assertCountEqual(
            photo.tags.values_list("name", flat=True), ["beach", "sunny"]
        )

    @override_settings(PHOTO_UPLOAD_ALLOWED_EMAILS={"alice@example.com"})
    def test_non_whitelisted_user_cannot_upload_photo(self):
        self.client.login(username="bob", password="pw12345")
        image = SimpleUploadedFile("new.gif", GIF_1X1, content_type="image/gif")

        response = self.client.post(
            reverse("home:upload"),
            {"title": "New Photo", "image": image, "tags": "beach, sunny"},
        )

        self.assertRedirects(response, reverse("home:gallery"))
        self.assertFalse(Photo.objects.filter(title="New Photo").exists())

    @override_settings(PHOTO_UPLOAD_ALLOWED_EMAILS={"alice@example.com"})
    def test_upload_link_hidden_for_non_whitelisted_user(self):
        self.client.login(username="bob", password="pw12345")
        response = self.client.get(reverse("home:gallery"))

        self.assertNotContains(response, reverse("home:upload"))


class HomeEmptyStateTests(TestCase):
    def test_home_with_no_photos(self):
        response = self.client.get(reverse("home:home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No photos have been uploaded yet.")
