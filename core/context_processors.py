def configuration_context(request):
    """Ajoute la configuration active à tous les templates"""
    try:
        from .models import get_configuration_active
        config = get_configuration_active()
        return {'config': config}
    except Exception as e:
        # En cas d'erreur, retourner une configuration par défaut
        from .models import CabinetConfiguration
        return {'config': CabinetConfiguration()}
# # core/context_processors.py
# def configuration_context(request):
#     """Ajoute la configuration active à tous les templates"""
#     from .models import get_configuration_active
#     try:
#         config = get_configuration_active()
#         return {'config': config}
#     except Exception as e:
#         # Retourner un objet config par défaut en cas d'erreur
#         from .models import CabinetConfiguration
#         return {'config': CabinetConfiguration(nom_cabinet="Cabinet Médical")}