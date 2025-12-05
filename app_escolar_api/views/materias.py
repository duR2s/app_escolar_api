from django.db.models import *
from django.db import transaction
from app_escolar_api.serializers import MateriaSerializer
from app_escolar_api.models import Materias
from rest_framework import permissions
from rest_framework import generics
from rest_framework import status
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

class MateriasAll(generics.ListAPIView):
    # Obtener la lista de todas las materias
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = MateriaSerializer
    
    def get(self, request, *args, **kwargs):
        materias = Materias.objects.all().order_by("nrc")
        lista = MateriaSerializer(materias, many=True).data
        return Response(lista, 200)

class MateriasView(generics.CreateAPIView):
    # Permisos por método
    def get_permissions(self):
        # Simplificado: todos requieren autenticación
        return [permissions.IsAuthenticated()]

    serializer_class = MateriaSerializer

    # Obtener materia por ID
    def get(self, request, *args, **kwargs):
        materia_id = request.GET.get("id")
        materia = get_object_or_404(Materias, id=materia_id)
        materia_data = MateriaSerializer(materia, many=False).data
        return Response(materia_data, 200)

    # Registrar nueva materia
    @transaction.atomic
    def post(self, request, *args, **kwargs):
        # Pasamos data directamente al serializador
        serializer = MateriaSerializer(data=request.data)
        
        if serializer.is_valid():
            # .save() maneja automáticamente las ForeignKeys (profesor) 
            # basándose en los nombres de campos del modelo.
            materia = serializer.save()
            return Response({"message": "Materia creada correctamente", "materia_id": materia.id}, 201)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # Actualizar materia
    @transaction.atomic
    def put(self, request, *args, **kwargs):
        materia_id = request.data.get("id")
        materia = get_object_or_404(Materias, id=materia_id)
        
        # partial=True permite actualizar solo algunos campos si es necesario
        serializer = MateriaSerializer(materia, data=request.data, partial=True)
        
        if serializer.is_valid():
            # Esto actualiza TODOS los campos enviados (nrc, nombre, profesor, etc.)
            # sin necesidad de extraerlos uno por uno.
            serializer.save()
            
            # Actualizamos el timestamp manualmente si es un requisito estricto que no maneja el modelo
            # (Aunque auto_now=True en el modelo sería mejor práctica)
            from datetime import datetime
            materia.update = datetime.now()
            materia.save()

            return Response({"message": "Materia actualizada correctamente", "materia": serializer.data}, 200)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # Eliminar materia
    @transaction.atomic
    def delete(self, request, *args, **kwargs):
        materia_id = request.GET.get("id")
        materia = get_object_or_404(Materias, id=materia_id)
        try:
            materia.delete()
            return Response({"details": "Materia eliminada correctamente"}, 200)
        except Exception as e:
            return Response({"details": "Algo pasó al eliminar la materia"}, 400)