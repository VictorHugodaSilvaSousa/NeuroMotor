from rest_framework.permissions import SAFE_METHODS, BasePermission


def eh_admin(user):
    return user.is_authenticated and user.is_staff


def profissional_de(user):
    return getattr(user, "profissional", None) if user.is_authenticated else None


def paciente_de(user):
    return getattr(user, "paciente", None) if user.is_authenticated else None


class PerfilPermission(BasePermission):
    """Admin: tudo. Profissional: CRUD sem DELETE nos seus pacientes. Paciente: somente leitura."""

    def has_permission(self, request, view):
        user = request.user
        if eh_admin(user):
            return True
        if profissional_de(user):
            if view.basename == "profissionais":
                return request.method in SAFE_METHODS
            return request.method != "DELETE"
        if paciente_de(user):
            return request.method in SAFE_METHODS and view.basename != "profissionais"
        return False
