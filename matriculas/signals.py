from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Perfil
from django.db.models.signals import post_save
from matriculas.models import Alumno
from login.models import Estudiante

@receiver(post_save, sender=User)
def crear_perfil_usuario(sender, instance, created, **kwargs):
    if created:
        Perfil.objects.create(user=instance)

@receiver(post_save, sender=User)
def guardar_perfil_usuario(sender, instance, **kwargs):
    if hasattr(instance, 'perfil'):
        instance.perfil.save()

def mapear_grado(grado_estudios):
    mapping = {
        '1s': 1,
        '2s': 2,
        '3s': 3,
        '4s': 4,
        '5s': 5,
        'pre': 6
    }
    return mapping.get(grado_estudios, 1)

@receiver(post_save, sender=Alumno)
def crear_estudiante_automatico(sender, instance, created, **kwargs):
    if created:
        Estudiante.objects.create(
            nombre=instance.nombres_completos,
            usuario=instance.codigo,
            contraseña=instance.dni,
            tipo_estudiante='estudiante',
            numCelular=instance.celular_llamadas,
            colegio=instance.colegio_de_procedencia or "",
            grado=mapear_grado(instance.grado_estudios),
            carrera=instance.carrera_tentativa or "",
            fechaCumple=instance.fecha_nacimiento or '1930-01-01',
            ciudad="",
        )