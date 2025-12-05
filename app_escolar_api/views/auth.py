from django.db.models import *
from app_escolar_api.serializers import *
from app_escolar_api.models import *
from rest_framework import permissions
from rest_framework import generics
from rest_framework import status
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.authtoken.models import Token
from rest_framework.response import Response

class CustomAuthToken(ObtainAuthToken):

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data,
                                           context={'request': request})
        
        # Validamos credenciales (username/email y password)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        
        if user.is_active:
            token, created = Token.objects.get_or_create(user=user)
            
            # --- SECCIÓN DE DEBUG (MIRA TU TERMINAL) ---
            print("\n" + "="*30)
            print(f" INTENTO DE LOGIN: {user.username}")
            
            roles = user.groups.all()
            # Obtenemos los nombres tal cual están en la BD
            raw_role_names = [role.name for role in roles]
            print(f" -> Grupos encontrados en BD: {raw_role_names}")
            
            # Verificación de seguridad: ¿Tiene grupos?
            if not raw_role_names:
                print(" -> ERROR: El usuario no tiene ningún grupo asignado.")
                print("="*30 + "\n")
                return Response({"details": "El usuario no tiene roles asignados"}, status=status.HTTP_403_FORBIDDEN)

            # Convertimos a minúsculas para comparar sin errores de 'Maestro' vs 'maestro'
            role_names_lower = [name.lower() for name in raw_role_names]
            print(f" -> Roles normalizados (minúsculas): {role_names_lower}")

            # --- LÓGICA DE SELECCIÓN DE ROL ---
            
            # 1. ¿Es Alumno?
            if 'alumno' in role_names_lower:
                print(" -> Coincidencia encontrada: ALUMNO")
                alumno = Alumnos.objects.filter(user=user).first()
                if not alumno:
                    print(" -> ERROR CRÍTICO: Tiene rol 'alumno' pero no registro en tabla Alumnos.")
                    return Response({"details": "Perfil de alumno no encontrado"}, 400)
                
                alumno_data = AlumnoSerializer(alumno).data
                alumno_data["token"] = token.key
                alumno_data["rol"] = "alumno"
                print(" -> Login Exitoso.")
                print("="*30 + "\n")
                return Response(alumno_data, 200)

            # 2. ¿Es Maestro?
            elif 'maestro' in role_names_lower:
                print(" -> Coincidencia encontrada: MAESTRO")
                maestro = Maestros.objects.filter(user=user).first()
                if not maestro:
                    print(" -> ERROR CRÍTICO: Tiene rol 'maestro' pero no registro en tabla Maestros.")
                    return Response({"details": "Perfil de maestro no encontrado"}, 400)
                
                maestro_data = MaestroSerializer(maestro).data
                maestro_data["token"] = token.key
                maestro_data["rol"] = "maestro"
                print(" -> Login Exitoso.")
                print("="*30 + "\n")
                return Response(maestro_data, 200)

            # 3. ¿Es Administrador?
            elif 'administrador' in role_names_lower:
                print(" -> Coincidencia encontrada: ADMINISTRADOR")
                admin = AdminSerializer(user, many=False).data
                admin['token'] = token.key
                admin["rol"] = "administrador"
                print(" -> Login Exitoso.")
                print("="*30 + "\n")
                return Response(admin, 200)

            else:
                print(f" -> FALLO: Los roles del usuario {raw_role_names} no coinciden con 'alumno', 'maestro' o 'administrador'.")
                print("="*30 + "\n")
                return Response({"details": "Rol no autorizado o desconocido"}, status=status.HTTP_403_FORBIDDEN)
            
        return Response({"details": "Usuario inactivo"}, status=status.HTTP_403_FORBIDDEN)

class Logout(generics.GenericAPIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        print("\n--- LOGOUT ---")
        user = request.user
        print(f"Usuario cerrando sesión: {user}")
        if user.is_active:
            # Borra el token para invalidarlo
            try:
                token = Token.objects.get(user=user)
                token.delete()
                print("Token eliminado correctamente.")
                return Response({'logout': True})
            except Token.DoesNotExist:
                print("El usuario no tenía token activo.")
                return Response({'logout': True}) # Respondemos true para que el front limpie
                
        return Response({'logout': False})