from functools import wraps

from django.http import HttpResponseForbidden

from .models import UserRole


def get_user_role(user):
    try:
        user_role = UserRole.objects.select_related('role').get(user=user)
        return user_role.role
    except UserRole.DoesNotExist:
        return None


def has_permission(*perm_names):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return HttpResponseForbidden("You do not have permission to access this page.")

            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)

            # Views can accept fallback permission names while roles are evolving.
            user_role = get_user_role(request.user)
            if user_role and user_role.permissions.filter(name__in=perm_names).exists():
                return view_func(request, *args, **kwargs)

            return HttpResponseForbidden("You do not have permission to access this page.")

        return _wrapped_view

    return decorator
