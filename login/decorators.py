from django.http import HttpResponseForbidden
from django.shortcuts import redirect
from functools import wraps
from django.contrib import messages

def estudiante_tipo_requerido(tipos_permitidos):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if request.user.is_authenticated and request.user.tipo_estudiante in tipos_permitidos:
                return view_func(request, *args, **kwargs)
            else:
                return HttpResponseForbidden("No tienes permiso para acceder a esta página.")
            user = request.user
            # Primero comprobar autenticación
            if not getattr(user, 'is_authenticated', False):
                return HttpResponseForbidden("No tienes permiso para acceder a esta página.")

            # Obtener tipo de usuario de forma segura. Si es un superuser de Django,
            # lo tratamos como 'administrador' para compatibilidad.
            user_tipo = None
            if hasattr(user, 'tipo_estudiante'):
                user_tipo = getattr(user, 'tipo_estudiante')
            elif getattr(user, 'is_superuser', False):
                user_tipo = 'administrador'

            if user_tipo in tipos_permitidos:
                return view_func(request, *args, **kwargs)
            return HttpResponseForbidden("No tienes permiso para acceder a esta página.")
        return _wrapped_view
    return decorator

def datos_actualizados_requerido(redirect_url_name='actualizar_datos'):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if request.user.is_authenticated and getattr(request.user, 'actualizado', '') == 'actualizado':
                return view_func(request, *args, **kwargs)
            else:
                messages.warning(request, "⚠️ Por favor, actualiza tus datos para continuar, solo se hace una sola vez.")
                return redirect(redirect_url_name)
            user = request.user
            # Si no está autenticado, redirigir al login (o permitir que @login_required maneje)
            if not getattr(user, 'is_authenticated', False):
                messages.warning(request, "⚠️ Por favor, inicia sesión para continuar.")
                return redirect(redirect_url_name)

            # Superusers asumimos que ya tienen permisos y no requieren actualizar datos
            if getattr(user, 'is_superuser', False):
                return view_func(request, *args, **kwargs)

            # Usuarios personalizados: comprobar el campo 'actualizado' de forma segura
            if getattr(user, 'actualizado', '') == 'actualizado':
                return view_func(request, *args, **kwargs)

            messages.warning(request, "⚠️ Por favor, actualiza tus datos para continuar, solo se hace una sola vez.")
            return redirect(redirect_url_name)
        return _wrapped_view
    return decorator