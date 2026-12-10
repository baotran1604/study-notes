from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import check_password, identify_hasher
from django.test import TestCase
from django.urls import reverse

from .models import Note, SessionEvent

User = get_user_model()


class NotebookTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.reader = User.objects.create_user("reader")
        cls.other = User.objects.create_user("other")
        cls.private = Note.objects.create(owner=cls.other, title="Private draft", body="Private body")

    def test_private_notes(self):
        address = reverse("note", args=[self.private.pk])
        self.assertRedirects(self.client.get(address), "/login/?next=" + address)
        self.client.force_login(self.reader)
        self.assertEqual(self.client.get(address).status_code, 404)
        self.assertNotContains(self.client.get("/"), self.private.title)
        self.client.force_login(self.other)
        self.assertContains(self.client.get(address), self.private.body)

    def test_password_storage_and_sign_in(self):
        password = "Maple paper notebook 761"
        for name in ["first_student", "second_student"]:
            response = self.client.post("/register/", {
                "username": name, "password1": password, "password2": password,
            })
            self.assertRedirects(response, "/login/")
        first = User.objects.get(username="first_student")
        second = User.objects.get(username="second_student")
        self.assertEqual(identify_hasher(first.password).algorithm, "pbkdf2_sha256")
        self.assertNotIn(password, first.password)
        self.assertNotEqual(first.password, second.password)
        self.assertTrue(check_password(password, first.password))
        self.assertRedirects(self.client.post("/login/", {
            "username": first.username, "password": password,
        }), "/")
        self.assertContains(self.client.get("/account/"), "pbkdf2_sha256")
        self.assertEqual(SessionEvent.objects.filter(user=first, kind="login").count(), 1)
        self.assertRedirects(self.client.post("/logout/"), "/login/")

        self.assertRedirects(self.client.post("/login/", {
            "username": first.username, "password": password,
        }), "/")
        self.assertContains(self.client.get("/account/"), "pbkdf2_sha256")

    def test_create_and_read_note(self):
        self.client.force_login(self.reader)
        response = self.client.post("/", {"title": "Revision", "body": "Read chapter two"})
        note = Note.objects.get(owner=self.reader)
        self.assertRedirects(response, reverse("note", args=[note.pk]))
        self.assertContains(self.client.get(response.url), "Read chapter two")
