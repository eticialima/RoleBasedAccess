from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render

from .decorators import get_user_role, has_permission
from .models import Module, Permission, Role, UserRole


def _build_dashboard_context(user):
    current_role = get_user_role(user)
    permissions = list(
        current_role.permissions.select_related('module').order_by('module__name', 'name')
    ) if current_role else []
    modules = {}

    # Group permissions by module so the dashboard can render them cleanly.
    for permission in permissions:
        modules.setdefault(permission.module.name, []).append(permission.name)

    users_with_role = UserRole.objects.filter(role__isnull=False).count()
    total_users = User.objects.count()

    return {
        'current_role': current_role,
        'permission_groups': modules.items(),
        'stats': {
            'roles': Role.objects.count(),
            'modules': Module.objects.count(),
            'permissions': Permission.objects.count(),
            'users': total_users,
            'users_without_role': total_users - users_with_role,
        },
        'top_roles': Role.objects.annotate(user_count=Count('userrole')).order_by('-user_count', 'name')[:5],
        'recent_users': User.objects.order_by('-date_joined', 'username')[:5],
    }


@login_required
def dashboard(request):
    context = _build_dashboard_context(request.user)
    if not context['current_role'] and not request.user.is_superuser:
        return render(request, 'core/no_role.html', context)
    return render(request, 'core/dashboard.html', context)


@login_required
@has_permission('listar_roles')
def role_list(request):
    roles = Role.objects.prefetch_related('permissions__module').order_by('name')
    return render(request, 'core/role_list.html', {'roles': roles})


@login_required
@has_permission('criar_role')
def role_create(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        permissions = request.POST.getlist('permissions')

        role = Role.objects.create(name=name)
        role.permissions.set(Permission.objects.filter(id__in=permissions))
        messages.success(request, 'Role created successfully.')
        return redirect('role_list')

    permissions = Permission.objects.select_related('module').order_by('module__name', 'name')
    return render(request, 'core/role_form.html', {'permissions': permissions})


@login_required
@has_permission('editar_role')
def role_edit(request, role_id):
    role = get_object_or_404(Role, id=role_id)

    if request.method == 'POST':
        name = request.POST.get('name')
        permissions = request.POST.getlist('permissions')

        role.name = name
        role.save()
        role.permissions.set(Permission.objects.filter(id__in=permissions))
        messages.success(request, 'Role updated successfully.')
        return redirect('role_list')

    permissions = Permission.objects.select_related('module').order_by('module__name', 'name')
    return render(request, 'core/role_form.html', {
        'role': role,
        'permissions': permissions,
    })


@login_required
@has_permission('gerenciar_usuarios')
def user_role_list(request):
    role_map = {
        relation.user_id: relation.role
        for relation in UserRole.objects.select_related('role')
    }
    users = []
    for user in User.objects.order_by('username'):
        users.append({
            'account': user,
            'role': role_map.get(user.id),
        })

    return render(request, 'core/user_role_list.html', {
        'users': users,
    })


@login_required
@has_permission('gerenciar_usuarios')
def user_role_edit(request, user_id):
    target_user = get_object_or_404(User, id=user_id)
    roles = Role.objects.order_by('name')
    user_role = UserRole.objects.filter(user=target_user).select_related('role').first()

    if request.method == 'POST':
        role_id = request.POST.get('role')

        if role_id:
            role = get_object_or_404(Role, id=role_id)
            user_role, _ = UserRole.objects.get_or_create(user=target_user)
            user_role.role = role
            user_role.save()
            messages.success(request, 'User role updated successfully.')
        else:
            UserRole.objects.filter(user=target_user).delete()
            messages.success(request, 'User role removed successfully.')

        return redirect('user_role_list')

    return render(request, 'core/user_role_form.html', {
        'target_user': target_user,
        'roles': roles,
        'user_role': user_role,
    })


@login_required
@has_permission('listar_modulos', 'listar_roles')
def module_list(request):
    modules = Module.objects.annotate(permission_count=Count('permission')).order_by('name')
    return render(request, 'core/module_list.html', {'modules': modules})


@login_required
@has_permission('criar_modulo', 'criar_role')
def module_create(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        Module.objects.create(name=name)
        messages.success(request, 'Module created successfully.')
        return redirect('module_list')

    return render(request, 'core/module_form.html')


@login_required
@has_permission('editar_modulo', 'editar_role')
def module_edit(request, module_id):
    module = get_object_or_404(Module, id=module_id)

    if request.method == 'POST':
        module.name = request.POST.get('name')
        module.save()
        messages.success(request, 'Module updated successfully.')
        return redirect('module_list')

    return render(request, 'core/module_form.html', {'module': module})


@login_required
@has_permission('listar_permissoes', 'listar_roles')
def permission_list(request):
    permissions = Permission.objects.select_related('module').order_by('module__name', 'name')
    return render(request, 'core/permission_list.html', {'permissions': permissions})


@login_required
@has_permission('criar_permissao', 'criar_role')
def permission_create(request):
    modules = Module.objects.order_by('name')

    if request.method == 'POST':
        name = request.POST.get('name')
        module_id = request.POST.get('module')
        module = get_object_or_404(Module, id=module_id)
        Permission.objects.create(name=name, module=module)
        messages.success(request, 'Permission created successfully.')
        return redirect('permission_list')

    return render(request, 'core/permission_form.html', {'modules': modules})


@login_required
@has_permission('editar_permissao', 'editar_role')
def permission_edit(request, permission_id):
    permission = get_object_or_404(Permission, id=permission_id)
    modules = Module.objects.order_by('name')

    if request.method == 'POST':
        permission.name = request.POST.get('name')
        permission.module = get_object_or_404(Module, id=request.POST.get('module'))
        permission.save()
        messages.success(request, 'Permission updated successfully.')
        return redirect('permission_list')

    return render(request, 'core/permission_form.html', {
        'permission': permission,
        'modules': modules,
    })
