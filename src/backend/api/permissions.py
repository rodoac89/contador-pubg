from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """Deja pasar solo a un usuario autenticado con ``is_staff``.

    El token es el de Django REST framework. La primera cuenta que se
    registra queda con ``is_staff`` y ``is_superuser``.
    """

    message = "Se necesita una cuenta de administración."

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.is_staff)
