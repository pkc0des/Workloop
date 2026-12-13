import json

from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from .models import Project, Message


class ReviewFlowTests(TestCase):
    """Freelancer submits a version for review; the client approves it or asks for changes."""

    def setUp(self):
        self.freelancer = User.objects.create_user("free", "free@x.com", "pw", role=User.Role.FREELANCER)
        self.client_user = User.objects.create_user("cli", "cli@x.com", "pw", role=User.Role.CLIENT)
        self.stranger = User.objects.create_user("other", "other@x.com", "pw", role=User.Role.CLIENT)
        self.project = Project.objects.create(
            owner=self.freelancer, client=self.client_user, name="Site", charge=100
        )

    def post(self, user, route, payload):
        self.client.force_login(user)
        return self.client.post(reverse(route), json.dumps(payload), content_type="application/json")

    def refresh_status(self):
        self.project.refresh_from_db()
        return self.project.status

    # ---------- submit_review ----------

    def test_freelancer_submits_for_review_and_note_is_posted(self):
        r = self.post(self.freelancer, "submit_review", {"project_id": self.project.id, "message": "v2 is up"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.refresh_status(), Project.Status.REVIEW)
        msg = Message.objects.get(project=self.project)
        self.assertEqual(msg.sender, self.freelancer)
        self.assertIn("v2 is up", msg.content)

    def test_submit_needs_a_client(self):
        self.project.client = None
        self.project.save()
        r = self.post(self.freelancer, "submit_review", {"project_id": self.project.id})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(self.refresh_status(), Project.Status.ACTIVE)

    def test_submit_only_from_active(self):
        self.project.status = Project.Status.DONE
        self.project.save()
        r = self.post(self.freelancer, "submit_review", {"project_id": self.project.id})
        self.assertEqual(r.status_code, 400)

    def test_client_cannot_submit(self):
        r = self.post(self.client_user, "submit_review", {"project_id": self.project.id})
        self.assertEqual(r.status_code, 404)

    # ---------- approve_version ----------

    def put_in_review(self):
        self.project.status = Project.Status.REVIEW
        self.project.save()

    def test_approve_sets_active_and_posts_message(self):
        self.put_in_review()
        r = self.post(self.client_user, "approve_review", {"project_id": self.project.id, "decision": "approve", "message": "Nice"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.refresh_status(), Project.Status.ACTIVE)
        msg = Message.objects.get(project=self.project)
        self.assertEqual(msg.sender, self.client_user)
        self.assertIn("Approved", msg.content)
        self.assertIn("Nice", msg.content)

    def test_approve_final_version_marks_done(self):
        self.put_in_review()
        r = self.post(self.client_user, "approve_review", {"project_id": self.project.id, "decision": "approve", "completed": True})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.refresh_status(), Project.Status.DONE)

    def test_request_changes_needs_a_note(self):
        self.put_in_review()
        r = self.post(self.client_user, "approve_review", {"project_id": self.project.id, "decision": "changes"})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(self.refresh_status(), Project.Status.REVIEW)
        self.assertFalse(Message.objects.exists())

    def test_request_changes_sets_active(self):
        self.put_in_review()
        r = self.post(self.client_user, "approve_review", {"project_id": self.project.id, "decision": "changes", "message": "Bigger logo"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.refresh_status(), Project.Status.ACTIVE)
        self.assertIn("Bigger logo", Message.objects.get().content)

    def test_cannot_approve_when_not_in_review(self):
        r = self.post(self.client_user, "approve_review", {"project_id": self.project.id, "decision": "approve"})
        self.assertEqual(r.status_code, 400)

    def test_only_the_projects_client_can_approve(self):
        self.put_in_review()
        for user in (self.freelancer, self.stranger):
            r = self.post(user, "approve_review", {"project_id": self.project.id, "decision": "approve"})
            self.assertEqual(r.status_code, 404)
        self.assertEqual(self.refresh_status(), Project.Status.REVIEW)

    def test_bad_input(self):
        self.put_in_review()
        self.client.force_login(self.client_user)
        r = self.client.post(reverse("approve_review"), "not json", content_type="application/json")
        self.assertEqual(r.status_code, 400)
        r = self.client.post(reverse("approve_review"), "[1, 2]", content_type="application/json")
        self.assertEqual(r.status_code, 400)
        r = self.post(self.client_user, "approve_review", {"project_id": self.project.id, "decision": "maybe"})
        self.assertEqual(r.status_code, 400)
        r = self.client.get(reverse("approve_review"))
        self.assertEqual(r.status_code, 405)

    # ---------- what view_project shows ----------

    def page(self, user):
        self.client.force_login(user)
        return self.client.get(reverse("view_project", args=[self.project.id])).content.decode()

    def test_forms_show_for_the_right_role_and_status(self):
        # Active: freelancer can submit, client sees no review form
        self.assertIn('id="submit-review-form"', self.page(self.freelancer))
        self.assertNotIn('id="approve-version-form"', self.page(self.client_user))

        # In review: client gets the review form, freelancer sees "waiting"
        self.put_in_review()
        self.assertIn('id="approve-version-form"', self.page(self.client_user))
        freelancer_page = self.page(self.freelancer)
        self.assertNotIn('id="submit-review-form"', freelancer_page)
        self.assertIn("review-waiting", freelancer_page)
