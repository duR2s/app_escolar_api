from django.contrib.auth.models import User
from rest_framework import serializers
from .models import *

class UserSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    first_name = serializers.CharField(required=True)
    last_name = serializers.CharField(required=True)
    email = serializers.CharField(required=True)

    class Meta:
        model = User
        fields = ('id','first_name','last_name', 'email')

class AdminSerializer(serializers.ModelSerializer):
    user=UserSerializer(read_only=True)
    class Meta:
        model = Administradores
        fields = '__all__'
        
class AlumnoSerializer(serializers.ModelSerializer):
    user=UserSerializer(read_only=True)
    class Meta:
        model = Alumnos
        fields = "__all__"

class MaestroSerializer(serializers.ModelSerializer):
    user=UserSerializer(read_only=True)
    class Meta:
        model = Maestros
        fields = '__all__'

class MateriaSerializer(serializers.ModelSerializer):
    # Opcional: Si deseas ver los detalles del profesor anidados en la respuesta GET
    # profesor = MaestroSerializer(read_only=True) 

    class Meta:
        model = Materias
        fields = '__all__'
        extra_kwargs = {
            'nrc': {
                'error_messages': {
                    'unique': 'El NRC ingresado ya existe para otra materia.'
                }
            }
        }

    def validate(self, data):
        """
        Validación para asegurar que la hora de inicio sea menor a la hora de fin.
        """
        hora_inicio = data.get('hora_inicio')
        hora_fin = data.get('hora_fin')

        # Si estamos actualizando (self.instance existe), y no se enviaron las horas,
        # usamos las que ya tiene la instancia.
        if self.instance:
            hora_inicio = hora_inicio or self.instance.hora_inicio
            hora_fin = hora_fin or self.instance.hora_fin

        if hora_inicio and hora_fin and hora_inicio >= hora_fin:
            raise serializers.ValidationError({
                "hora_fin": "La hora de finalización debe ser posterior a la hora de inicio."
            })
        
        return data

    def to_representation(self, instance):
        """
        Personalizamos la representación para incluir el nombre del profesor
        sin tener que anidar todo el serializador, útil para listas ligeras.
        """
        response = super().to_representation(instance)
        if instance.profesor:
            response['profesor_nombre'] = f"{instance.profesor.user.first_name} {instance.profesor.user.last_name}"
        return response