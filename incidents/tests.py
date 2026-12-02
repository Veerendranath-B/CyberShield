
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import Client, TestCase
from django.urls import reverse

from .models import Incident, AuditLog


class IncidentSecurityTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        User = get_user_model()

        # These accounts exist only in the test database.
        cls.admin = User.objects.create_superuser(
            username="admin_test",
            email="admin@example.test",
            password="TestPassword123!",
        )

        cls.analyst = User.objects.create_user(
            username="analyst_test",
            password="TestPassword123!",
            is_staff=False,
        )

        analyst_group = Group.objects.create(name="Analyst")
        cls.analyst.groups.add(analyst_group)

        cls.admin_incident = Incident.objects.create(
            title="Admin-owned Incident",
            description="Administrator test record",
            severity="High",
            status="Open",
            reported_by=cls.admin,
        )

        cls.analyst_incident = Incident.objects.create(
            title="Analyst-owned Incident",
            description="Analyst test record",
            severity="Medium",
            status="Open",
            reported_by=cls.analyst,
        )

    def incident_data(self, **changes):
        data = {
            "title": "New Security Incident",
            "description": "Automated testing incident",
            "severity": "High",
            "status": "Open",
        }
        data.update(changes)
        return data

    def test_01_anonymous_access_redirects_to_login(self):
        urls = [
            reverse("dashboard"),
            reverse("incident_create"),
            reverse("incident_update", args=[self.admin_incident.pk]),
            reverse("incident_delete", args=[self.admin_incident.pk]),
        ]

        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 302)
                self.assertIn(
                    "/accounts/login/?next=",
                    response["Location"],
                )

    def test_02_analyst_login(self):
        response = self.client.post(
            reverse("login"),
            {
                "username": "analyst_test",
                "password": "TestPassword123!",
            },
        )
        self.assertRedirects(response, reverse("dashboard"))

    def test_03_admin_sees_all_incidents(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse("dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Admin-owned Incident")
        self.assertContains(response, "Analyst-owned Incident")

    def test_04_analyst_sees_only_own_incidents(self):
        self.client.force_login(self.analyst)
        response = self.client.get(reverse("dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Analyst-owned Incident")
        self.assertNotContains(response, "Admin-owned Incident")

    def test_05_analyst_can_create_incident(self):
        self.client.force_login(self.analyst)

        response = self.client.post(
            reverse("incident_create"),
            self.incident_data(
                reported_by=self.admin.pk
            ),
        )

        self.assertEqual(response.status_code, 302)

        new_incident = Incident.objects.get(
            title="New Security Incident"
        )

        # A submitted reporter ID must not override the
        # actual logged-in user.
        self.assertEqual(
            new_incident.reported_by,
            self.analyst,
        )

    def test_06_analyst_can_edit_own_incident(self):
        self.client.force_login(self.analyst)

        response = self.client.post(
            reverse(
                "incident_update",
                args=[self.analyst_incident.pk],
            ),
            self.incident_data(
                title="Analyst-owned Incident",
                status="In Progress",
            ),
        )

        self.assertEqual(response.status_code, 302)

        self.analyst_incident.refresh_from_db()
        self.assertEqual(
            self.analyst_incident.status,
            "In Progress",
        )

    def test_07_analyst_cannot_edit_admin_incident(self):
        self.client.force_login(self.analyst)

        url = reverse(
            "incident_update",
            args=[self.admin_incident.pk],
        )

        self.assertEqual(
            self.client.get(url).status_code,
            404,
        )

        self.assertEqual(
            self.client.post(
                url,
                self.incident_data(status="Closed"),
            ).status_code,
            404,
        )

        self.admin_incident.refresh_from_db()
        self.assertEqual(self.admin_incident.status, "Open")

    def test_08_analyst_cannot_delete_incidents(self):
        self.client.force_login(self.analyst)

        for incident in [
            self.admin_incident,
            self.analyst_incident,
        ]:
            url = reverse(
                "incident_delete",
                args=[incident.pk],
            )

            with self.subTest(incident=incident.pk):
                self.assertEqual(
                    self.client.get(url).status_code,
                    403,
                )
                self.assertEqual(
                    self.client.post(url).status_code,
                    403,
                )
                self.assertTrue(
                    Incident.objects.filter(pk=incident.pk).exists()
                )

    def test_09_admin_deletion_requires_post(self):
        self.client.force_login(self.admin)

        url = reverse(
            "incident_delete",
            args=[self.admin_incident.pk],
        )

        # Viewing the confirmation page must not delete.
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertTrue(
            Incident.objects.filter(
                pk=self.admin_incident.pk
            ).exists()
        )

        # Submitting the confirmation deletes the record.
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)
        self.assertFalse(
            Incident.objects.filter(
                pk=self.admin_incident.pk
            ).exists()
        )

    def test_10_invalid_form_is_rejected(self):
        self.client.force_login(self.analyst)

        before = Incident.objects.count()

        response = self.client.post(
            reverse("incident_create"),
            self.incident_data(title=""),
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Incident.objects.count(), before)

    def test_11_csrf_protection(self):
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.analyst)

        before = Incident.objects.count()

        # Deliberately omit the CSRF token.
        response = csrf_client.post(
            reverse("incident_create"),
            self.incident_data(),
        )

        self.assertEqual(response.status_code, 403)
        self.assertEqual(Incident.objects.count(), before)

    def test_12_analyst_cannot_access_django_admin(self):
        self.client.force_login(self.analyst)

        response = self.client.get("/admin/")

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            response["Location"].startswith("/admin/login/")
        )


class AuditLoggingTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()

        cls.audit_admin = User.objects.create_superuser(
            username="audit_admin",
            email="audit_admin@example.test",
            password="AuditTest123!",
        )

        cls.audit_analyst = User.objects.create_user(
            username="audit_analyst",
            password="AuditTest123!",
        )

        group, _ = Group.objects.get_or_create(name="Analyst")
        cls.audit_analyst.groups.add(group)

        cls.sample_incident = Incident.objects.create(
            title="Audit sample incident",
            description="Fictional test incident",
            severity="Low",
            status="Open",
            reported_by=cls.audit_admin,
        )

    
    def test_01_successful_login_is_logged(self):
        response = self.client.post(
            "/accounts/login/",
            {
                "username": "audit_analyst",
                "password": "AuditTest123!",
            },
            REMOTE_ADDR="127.0.0.1",
        )

        self.assertEqual(response.status_code, 302)

        self.assertEqual(
            self.client.session.get("_auth_user_id"),
            str(self.audit_analyst.pk),
        )

        self.assertTrue(
            AuditLog.objects.filter(
                event=AuditLog.Event.LOGIN_SUCCESS,
                actor=self.audit_analyst,
                ip_address="127.0.0.1",
            ).exists()
        )

    
    def test_02_failed_login_does_not_log_password(self):
        bad_password = "IncorrectPasswordForAuditTest"

        response = self.client.post(
            "/accounts/login/",
            {
                "username": "audit_analyst",
                "password": bad_password,
            },
            REMOTE_ADDR="127.0.0.1",
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(
            "_auth_user_id",
            self.client.session,
        )

        event = AuditLog.objects.filter(
            event=AuditLog.Event.LOGIN_FAILED,
            username="audit_analyst",
        ).latest("id")

        self.assertEqual(
            event.ip_address,
            "127.0.0.1",
        )

        self.assertNotIn(
            bad_password,
            event.username + event.details,
        )


    def test_03_incident_crud_is_logged(self):
        self.client.force_login(self.audit_analyst)

        data = {
            "title": "Audit CRUD test",
            "description": "Fictional report",
            "severity": "High",
            "status": "Open",
        }

        response = self.client.post(
            reverse("incident_create"), data
        )
        self.assertEqual(response.status_code, 302)

        incident = Incident.objects.get(title="Audit CRUD test")

        self.assertTrue(AuditLog.objects.filter(
            event=AuditLog.Event.INCIDENT_CREATED,
            incident_id=incident.pk,
        ).exists())

        data["status"] = "In Progress"

        response = self.client.post(
            reverse("incident_update", args=[incident.pk]),
            data,
        )
        self.assertEqual(response.status_code, 302)

        self.assertTrue(AuditLog.objects.filter(
            event=AuditLog.Event.INCIDENT_UPDATED,
            incident_id=incident.pk,
        ).exists())

        self.client.force_login(self.audit_admin)

        response = self.client.post(
            reverse("incident_delete", args=[incident.pk])
        )
        self.assertEqual(response.status_code, 302)

        self.assertTrue(AuditLog.objects.filter(
            event=AuditLog.Event.INCIDENT_DELETED,
            incident_id=incident.pk,
        ).exists())

    def test_04_denied_deletion_is_logged(self):
        self.client.force_login(self.audit_analyst)

        response = self.client.post(
            reverse(
                "incident_delete",
                args=[self.sample_incident.pk],
            )
        )

        self.assertEqual(response.status_code, 403)

        self.assertTrue(AuditLog.objects.filter(
            event=AuditLog.Event.ACCESS_DENIED,
            actor=self.audit_analyst,
            incident_id=self.sample_incident.pk,
        ).exists())

    def test_05_cross_owner_access_is_logged(self):
        self.client.force_login(self.audit_analyst)

        response = self.client.get(
            reverse(
                "incident_update",
                args=[self.sample_incident.pk],
            )
        )

        self.assertEqual(response.status_code, 404)

        self.assertTrue(AuditLog.objects.filter(
            event=AuditLog.Event.ACCESS_DENIED,
            actor=self.audit_analyst,
            incident_id=self.sample_incident.pk,
        ).exists())
