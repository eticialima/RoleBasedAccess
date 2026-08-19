from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Module, Permission, Role, UserRole


class CoreViewsTests(TestCase):
    def setUp(self):
        self.management_module = Module.objects.create(name='Gerencia')
        self.dashboard_permission = Permission.objects.create(
            name='visualizar_dashboard',
            module=self.management_module,
        )
        self.list_roles_permission = Permission.objects.create(
            name='listar_roles',
            module=self.management_module,
        )
        self.create_role_permission = Permission.objects.create(
            name='criar_role',
            module=self.management_module,
        )
        self.edit_role_permission = Permission.objects.create(
            name='editar_role',
            module=self.management_module,
        )
        self.manage_users_permission = Permission.objects.create(
            name='gerenciar_usuarios',
            module=self.management_module,
        )

        self.manager_role = Role.objects.create(name='Gerente')
        self.manager_role.permissions.set([
            self.dashboard_permission,
            self.list_roles_permission,
            self.create_role_permission,
            self.edit_role_permission,
            self.manage_users_permission,
        ])

    def test_dashboard_shows_onboarding_when_user_has_no_role(self):
        user = User.objects.create_user(username='sem_funcao', password='senha123')
        self.client.login(username='sem_funcao', password='senha123')

        response = self.client.get(reverse('dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core/no_role.html')

    def test_role_list_returns_forbidden_when_user_has_no_role(self):
        user = User.objects.create_user(username='bloqueado', password='senha123')
        self.client.login(username='bloqueado', password='senha123')

        response = self.client.get(reverse('role_list'))

        self.assertEqual(response.status_code, 403)

    def test_user_role_edit_assigns_role(self):
        manager = User.objects.create_user(username='gestor', password='senha123')
        target_user = User.objects.create_user(username='membro', password='senha123')
        collaborator_role = Role.objects.create(name='Colaborador')

        UserRole.objects.create(user=manager, role=self.manager_role)
        self.client.login(username='gestor', password='senha123')

        response = self.client.post(
            reverse('user_role_edit', args=[target_user.id]),
            {'role': collaborator_role.id},
        )

        self.assertRedirects(response, reverse('user_role_list'))
        self.assertEqual(UserRole.objects.get(user=target_user).role, collaborator_role)

    def test_user_role_edit_removes_role_when_blank(self):
        manager = User.objects.create_user(username='gestor2', password='senha123')
        target_user = User.objects.create_user(username='membro2', password='senha123')
        collaborator_role = Role.objects.create(name='Colaborador 2')

        UserRole.objects.create(user=manager, role=self.manager_role)
        UserRole.objects.create(user=target_user, role=collaborator_role)
        self.client.login(username='gestor2', password='senha123')

        response = self.client.post(
            reverse('user_role_edit', args=[target_user.id]),
            {'role': ''},
        )

        self.assertRedirects(response, reverse('user_role_list'))
        self.assertFalse(UserRole.objects.filter(user=target_user).exists())

    def test_module_list_allows_fallback_permission(self):
        manager = User.objects.create_user(username='gestor3', password='senha123')
        UserRole.objects.create(user=manager, role=self.manager_role)
        self.client.login(username='gestor3', password='senha123')

        response = self.client.get(reverse('module_list'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core/module_list.html')

    def test_permission_create_persists_new_permission(self):
        manager = User.objects.create_user(username='gestor4', password='senha123')
        UserRole.objects.create(user=manager, role=self.manager_role)
        self.client.login(username='gestor4', password='senha123')

        response = self.client.post(
            reverse('permission_create'),
            {
                'name': 'aprovar_solicitacao',
                'module': self.management_module.id,
            },
        )

        self.assertRedirects(response, reverse('permission_list'))
        self.assertTrue(
            Permission.objects.filter(
                name='aprovar_solicitacao',
                module=self.management_module,
            ).exists()
        )

    def test_superuser_can_access_protected_views_without_role(self):
        admin = User.objects.create_superuser(
            username='root',
            email='root@example.com',
            password='senha123',
        )
        self.client.login(username='root', password='senha123')

        response = self.client.get(reverse('module_list'))

        self.assertEqual(response.status_code, 200)
