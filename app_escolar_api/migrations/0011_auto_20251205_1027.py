from django.db import migrations

def unificar_roles(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    User = apps.get_model('auth', 'User') # O tu modelo de usuario personalizado

    # Diccionario: 'Nombre Incorrecto': 'Nombre Correcto'
    correcciones = {
        'alumnos': 'alumno',
        'maestros': 'maestro',
    }

    for incorrecto, correcto in correcciones.items():
        # Verificar si existe el grupo incorrecto
        try:
            grupo_incorrecto = Group.objects.get(name=incorrecto)
        except Group.DoesNotExist:
            continue # Si no existe, pasamos al siguiente

        # Verificar si existe el grupo correcto
        grupo_correcto, created = Group.objects.get_or_create(name=correcto)

        # Mover usuarios del grupo incorrecto al correcto
        # Usamos .add() que maneja la relación ManyToMany sin duplicar
        usuarios_afectados = grupo_incorrecto.user_set.all()
        for usuario in usuarios_afectados:
            usuario.groups.add(grupo_correcto)
            # Opcional: remover del grupo incorrecto ahora, 
            # aunque se eliminará el grupo entero abajo.
        
        # Eliminar el grupo incorrecto
        print(f"Fusionados {len(usuarios_afectados)} usuarios de '{incorrecto}' a '{correcto}'.")
        grupo_incorrecto.delete()

class Migration(migrations.Migration):

    dependencies = [
        # Asegúrate de que dependa de la última migración de tu app
        ('app_escolar_api', '0010_materias'), 
    ]

    operations = [
        migrations.RunPython(unificar_roles),
    ]