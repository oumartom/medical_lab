from django.http import HttpResponseForbidden
from django.contrib.auth.decorators import login_required
from functools import wraps

def role_required(allowed_roles):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return login_required(view_func)(request, *args, **kwargs)
            
            # Vérifier le rôle via UserProfile
            if hasattr(request.user, 'profile'):
                user_role = request.user.profile.role
                if user_role in allowed_roles or request.user.is_superuser:
                    return view_func(request, *args, **kwargs)
            
            return HttpResponseForbidden("Accès refusé - Rôle insuffisant")
        return _wrapped_view
    return decorator