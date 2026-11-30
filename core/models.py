from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import Q


class CustomUser(AbstractUser):
	pass


class WorkStatus(models.TextChoices):
	TODO = "todo", "To do"
	IN_PROGRESS = "in_progress", "In progress"
	DONE = "done", "Done"


class Workspace(models.Model):
	name = models.CharField(max_length=150)
	description = models.TextField(blank=True)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	def __str__(self):
		return self.name


class WorkspaceMembership(models.Model):
	class Role(models.TextChoices):
		OWNER = "owner", "Owner"
		ADMIN = "admin", "Admin"
		MEMBER = "member", "Member"
		VIEWER = "viewer", "Viewer"

	workspace = models.ForeignKey(
		Workspace,
		on_delete=models.CASCADE,
		related_name="memberships",
	)
	user = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.CASCADE,
		related_name="workspace_memberships",
	)
	role = models.CharField(max_length=10, choices=Role.choices)
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		constraints = [
			models.UniqueConstraint(
				fields=("workspace", "user"),
				name="unique_workspace_membership",
			),
			models.UniqueConstraint(
				fields=("workspace",),
				condition=Q(role="owner"),
				name="unique_workspace_owner",
			),
		]

	def __str__(self):
		return f"{self.user} - {self.workspace} ({self.role})"


class Project(models.Model):
	workspace = models.ForeignKey(
		Workspace,
		on_delete=models.CASCADE,
		related_name="projects",
	)
	name = models.CharField(max_length=150)
	description = models.TextField(blank=True)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	def __str__(self):
		return self.name


class Task(models.Model):
	project = models.ForeignKey(
		Project,
		on_delete=models.CASCADE,
		related_name="tasks",
	)
	title = models.CharField(max_length=200)
	description = models.TextField(blank=True)
	status = models.CharField(
		max_length=20,
		choices=WorkStatus.choices,
		default=WorkStatus.TODO,
	)
	due_date = models.DateField(null=True, blank=True)
	created_by = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.SET_NULL,
		null=True,
		blank=True,
		related_name="created_tasks",
	)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	def __str__(self):
		return self.title


class Subtask(models.Model):
	task = models.ForeignKey(
		Task,
		on_delete=models.CASCADE,
		related_name="subtasks",
	)
	title = models.CharField(max_length=200)
	description = models.TextField(blank=True)
	status = models.CharField(
		max_length=20,
		choices=WorkStatus.choices,
		default=WorkStatus.TODO,
	)
	due_date = models.DateField(null=True, blank=True)
	created_by = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.SET_NULL,
		null=True,
		blank=True,
		related_name="created_subtasks",
	)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	def __str__(self):
		return self.title


class Comment(models.Model):
	author = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.SET_NULL,
		null=True,
		related_name="comments",
	)
	task = models.ForeignKey(
		Task,
		on_delete=models.CASCADE,
		null=True,
		blank=True,
		related_name="comments",
	)
	subtask = models.ForeignKey(
		Subtask,
		on_delete=models.CASCADE,
		null=True,
		blank=True,
		related_name="comments",
	)
	body = models.TextField()
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		constraints = [
			models.CheckConstraint(
				condition=(
					Q(task__isnull=False, subtask__isnull=True)
					| Q(task__isnull=True, subtask__isnull=False)
				),
				name="comment_has_exactly_one_target",
			),
		]

	def __str__(self):
		return f"Comment by {self.author or 'deleted user'}"
