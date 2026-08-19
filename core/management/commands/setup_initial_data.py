from django.core.management.base import BaseCommand

from core.models import Module, Permission, Role


class Command(BaseCommand):
    help = 'Set up initial data for the role-based access control system'

    def handle(self, *args, **kwargs):
        modules = {
            'Standard User': [
                'visualizar_perfil',
                'editar_perfil',
                'alterar_senha',
            ],
            'Contributor': [
                'visualizar_tarefas',
                'criar_tarefa',
                'editar_tarefa',
                'excluir_tarefa',
            ],
            'Manager': [
                'visualizar_dashboard',
                'listar_roles',
                'criar_role',
                'editar_role',
                'gerenciar_usuarios',
                'listar_modulos',
                'criar_modulo',
                'editar_modulo',
                'listar_permissoes',
                'criar_permissao',
                'editar_permissao',
                'criar_projeto',
                'editar_projeto',
                'excluir_projeto',
                'visualizar_relatorios',
            ],
        }

        created_modules = {}
        for module_name, permission_names in modules.items():
            module, _ = Module.objects.get_or_create(name=module_name)
            created_modules[module_name] = module
            for permission_name in permission_names:
                Permission.objects.get_or_create(
                    name=permission_name,
                    module=module,
                )

        role_admin, _ = Role.objects.get_or_create(name='Administrator')
        role_contributor, _ = Role.objects.get_or_create(name='Contributor')
        role_standard_user, _ = Role.objects.get_or_create(name='Standard User')

        role_admin.permissions.set(Permission.objects.all())
        role_contributor.permissions.set(Permission.objects.filter(
            module__in=[
                created_modules['Standard User'],
                created_modules['Contributor'],
            ]
        ))
        role_standard_user.permissions.set(Permission.objects.filter(
            module=created_modules['Standard User']
        ))

        self.stdout.write(self.style.SUCCESS('Initial RBAC data configured successfully.'))
