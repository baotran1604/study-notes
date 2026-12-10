from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Note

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
