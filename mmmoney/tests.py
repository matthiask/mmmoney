from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from mmmoney.models import Access, Client, Entry, List


class MmmoneyTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.client_obj = Client.objects.create(name="Home")
        cls.alice = User.objects.create_user(
            "alice", "alice@example.com", "pw", first_name="Alice"
        )
        cls.bob = User.objects.create_user(
            "bob", "bob@example.com", "pw", first_name="Bob"
        )
        for user in (cls.alice, cls.bob):
            Access.objects.create(client=cls.client_obj, user=user)

        cls.groceries = List.objects.create(client=cls.client_obj, name="Groceries")
        cls.alice_private = List.objects.create(
            client=cls.client_obj, name="Alice private", personal=cls.alice
        )

        other = Client.objects.create(name="Other")
        cls.eve = User.objects.create_user("eve", "eve@example.com", "pw")
        Access.objects.create(client=other, user=cls.eve)
        cls.other_list = List.objects.create(client=other, name="Other list")

    def entry(self, user, entry_list, total, notes, **kwargs):
        return Entry.objects.create(
            client=entry_list.client,
            paid_by=user,
            list=entry_list,
            total=Decimal(total),
            notes=notes,
            **kwargs,
        )

    def test_anonymous_redirected_to_login(self):
        for name in ("mmmoney_entry_list", "mmmoney_entry_stats", "mmmoney_entry_add"):
            response = self.client.get(reverse(name))
            self.assertEqual(response.status_code, 302, name)
            self.assertIn(reverse("login"), response["Location"])

    def test_login_page(self):
        self.assertEqual(self.client.get(reverse("login")).status_code, 200)

    def test_logout(self):
        self.client.force_login(self.alice)
        response = self.client.get(reverse("mmmoney_entry_list"))
        self.assertContains(response, f'action="{reverse("logout")}"')
        self.client.post(reverse("logout"))
        response = self.client.get(reverse("mmmoney_entry_list"))
        self.assertEqual(response.status_code, 302)

    def test_htdocs(self):
        for path in (
            "/favicon.ico",
            "/manifest.json",
            "/icon.svg",
            "/icon-maskable-512.png",
        ):
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200, path)
            # Read the FileResponse, closing it would close the DB connection
            self.assertTrue(b"".join(response.streaming_content))

    def test_list_shows_own_client_and_lists_only(self):
        self.entry(self.alice, self.groceries, "10.00", "Bread")
        self.entry(self.alice, self.alice_private, "20.00", "Secret")
        self.entry(self.eve, self.other_list, "30.00", "Foreign")

        self.client.force_login(self.alice)
        response = self.client.get(reverse("mmmoney_entry_list"))
        self.assertContains(response, "Bread")
        self.assertContains(response, "Secret")
        self.assertNotContains(response, "Foreign")

        self.client.force_login(self.bob)
        response = self.client.get(reverse("mmmoney_entry_list"))
        self.assertContains(response, "Bread")
        self.assertNotContains(response, "Secret")
        self.assertNotContains(response, "Foreign")

    def test_add_entry(self):
        self.client.force_login(self.alice)
        response = self.client.get(reverse("mmmoney_entry_add"))
        self.assertContains(response, "Groceries")
        self.assertContains(response, "Alice private")
        self.assertNotContains(response, "Other list")

        response = self.client.post(
            reverse("mmmoney_entry_add"),
            {
                "date": date.today().isoformat(),
                "paid_by": self.alice.pk,
                "list": self.groceries.pk,
                "total": "12.50",
                "notes": "Cheese",
            },
        )
        self.assertRedirects(response, reverse("mmmoney_entry_list"))
        entry = Entry.objects.get()
        self.assertEqual(entry.client, self.client_obj)
        self.assertEqual(entry.total, Decimal("12.50"))

    def test_add_entry_rejects_other_clients_list(self):
        self.client.force_login(self.alice)
        response = self.client.post(
            reverse("mmmoney_entry_add"),
            {
                "date": date.today().isoformat(),
                "paid_by": self.alice.pk,
                "list": self.other_list.pk,
                "total": "1.00",
                "notes": "Nope",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Entry.objects.exists())

    def test_edit_entry(self):
        entry = self.entry(self.alice, self.groceries, "10.00", "Bread")
        self.client.force_login(self.bob)
        url = entry.urls.url("edit")
        self.assertEqual(self.client.get(url).status_code, 200)
        response = self.client.post(
            url,
            {
                "date": entry.date.isoformat(),
                "paid_by": self.alice.pk,
                "list": self.groceries.pk,
                "total": "11.00",
                "notes": "Bread and butter",
            },
        )
        self.assertRedirects(response, reverse("mmmoney_entry_list"))
        entry.refresh_from_db()
        self.assertEqual(entry.notes, "Bread and butter")

    def test_other_clients_and_private_entries_not_editable(self):
        foreign = self.entry(self.eve, self.other_list, "30.00", "Foreign")
        private = self.entry(self.alice, self.alice_private, "20.00", "Secret")
        self.client.force_login(self.bob)
        self.assertEqual(self.client.get(foreign.urls.url("edit")).status_code, 404)
        self.assertEqual(self.client.get(private.urls.url("edit")).status_code, 404)

    def test_only_payer_may_delete(self):
        entry = self.entry(self.alice, self.groceries, "10.00", "Bread")

        self.client.force_login(self.bob)
        self.client.post(entry.urls.url("delete"))
        self.assertTrue(Entry.objects.filter(pk=entry.pk).exists())

        self.client.force_login(self.alice)
        self.client.post(entry.urls.url("delete"))
        self.assertFalse(Entry.objects.filter(pk=entry.pk).exists())

    def test_stats(self):
        today = date.today()
        last_year = today.replace(year=today.year - 1, day=1)
        self.entry(self.alice, self.groceries, "30.00", "This year")
        self.entry(self.bob, self.groceries, "10.00", "Last year", date=last_year)
        self.entry(self.alice, self.alice_private, "5.00", "Private")
        self.entry(self.eve, self.other_list, "1000.00", "Foreign")

        self.client.force_login(self.alice)
        response = self.client.get(reverse("mmmoney_entry_stats"))
        self.assertEqual(response.status_code, 200)
        context = response.context

        # Alice, Bob, then Alice's balance
        self.assertEqual(context["users"], [self.alice, self.bob])
        self.assertEqual(context["until_last_year_sum"], [0, Decimal("10.00"), -5])
        self.assertEqual(context["client_sum"], [Decimal("30.00"), 0, Decimal("15.00")])
        self.assertEqual(context["total_sum"], [30, 10, 10])
        self.assertEqual(context["personal_sum"], Decimal("5.00"))
        self.assertEqual(context["years"], [today.year - 1])
