from django.contrib.auth.models import AbstractUser, get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase

from .models import Comment, Project, Subtask, Task, Workspace, WorkspaceMembership


class ProjectManagementModelTests(TestCase):
	def setUp(self):
		self.user = get_user_model().objects.create_user(
			username="owner",
			password="test-password",
		)
		self.second_user = get_user_model().objects.create_user(
			username="member",
			password="test-password",
		)
		self.workspace = Workspace.objects.create(name="Workspace")
		self.project = Project.objects.create(
			workspace=self.workspace,
			name="Project",
		)
		self.task = Task.objects.create(
			project=self.project,
			title="Task",
			created_by=self.user,
		)
		self.subtask = Subtask.objects.create(
			task=self.task,
			title="Subtask",
			created_by=self.user,
		)

	def test_custom_user_inherits_abstract_user(self):
		self.assertTrue(issubclass(get_user_model(), AbstractUser))

	def test_user_can_only_have_one_membership_per_workspace(self):
		WorkspaceMembership.objects.create(
			workspace=self.workspace,
			user=self.user,
			role=WorkspaceMembership.Role.OWNER,
		)

		with self.assertRaises(IntegrityError):
			with transaction.atomic():
				WorkspaceMembership.objects.create(
					workspace=self.workspace,
					user=self.user,
					role=WorkspaceMembership.Role.MEMBER,
				)

	def test_workspace_can_only_have_one_owner(self):
		WorkspaceMembership.objects.create(
			workspace=self.workspace,
			user=self.user,
			role=WorkspaceMembership.Role.OWNER,
		)

		with self.assertRaises(IntegrityError):
			with transaction.atomic():
				WorkspaceMembership.objects.create(
					workspace=self.workspace,
					user=self.second_user,
					role=WorkspaceMembership.Role.OWNER,
				)

	def test_task_hierarchy_and_creator_relations(self):
		self.assertEqual(self.task.project, self.project)
		self.assertEqual(self.subtask.task, self.task)
		self.assertEqual(self.task.created_by, self.user)
		self.assertEqual(self.subtask.created_by, self.user)

	def test_comment_must_have_exactly_one_target(self):
		with self.assertRaises(IntegrityError):
			with transaction.atomic():
				Comment.objects.create(author=self.user, body="No target")

		with self.assertRaises(IntegrityError):
			with transaction.atomic():
				Comment.objects.create(
					author=self.user,
					task=self.task,
					subtask=self.subtask,
					body="Two targets",
				)

	def test_comment_can_target_task_or_subtask(self):
		task_comment = Comment.objects.create(
			author=self.user,
			task=self.task,
			body="Task comment",
		)
		subtask_comment = Comment.objects.create(
			author=self.user,
			subtask=self.subtask,
			body="Subtask comment",
		)

		self.assertEqual(task_comment.task, self.task)
		self.assertEqual(subtask_comment.subtask, self.subtask)
