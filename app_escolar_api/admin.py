from django.contrib import admin
from app_escolar_api.models import *

# Configuración global para títulos del Admin (Opcional, mejora la estética)
admin.site.site_header = "Administración Escolar API"
admin.site.site_title = "Portal de Administración"
admin.site.index_title = "Bienvenido al Sistema de Gestión Escolar"

@admin.register(Administradores)
class AdministradoresAdmin(admin.ModelAdmin):
    # Columnas que se ven en la tabla principal
    list_display = ("id", "get_full_name", "rfc", "telefono", "ocupacion", "creation")
    # Campos de búsqueda (Permite buscar por datos del usuario relacionado)
    search_fields = ("user__username", "user__first_name", "user__last_name", "user__email", "rfc")
    # Filtros laterales
    list_filter = ("ocupacion", "creation")
    # Campos que no se pueden editar
    readonly_fields = ("creation", "update")
    
    # Organización del formulario de edición
    fieldsets = (
        ("Información de Usuario", {
            "fields": ("user",)
        }),
        ("Datos Personales", {
            "fields": ("telefono", "rfc", "edad", "ocupacion")
        }),
        ("Datos Administrativos", {
            "fields": ("clave_admin",)
        }),
        ("Auditoría", {
            "fields": ("creation", "update"),
            "classes": ("collapse",) # Oculta esta sección por defecto para limpiar la vista
        }),
    )

    @admin.display(description="Nombre Completo", ordering="user__first_name")
    def get_full_name(self, obj):
        return f"{obj.user.first_name} {obj.user.last_name}"


@admin.register(Alumnos)
class AlumnosAdmin(admin.ModelAdmin):
    list_display = ("matricula", "get_full_name", "curp", "rfc", "edad", "creation")
    search_fields = ("matricula", "user__first_name", "user__last_name", "curp", "rfc")
    list_filter = ("edad", "ocupacion")
    readonly_fields = ("creation", "update")
    
    fieldsets = (
        ("Credenciales", {
            "fields": ("user", "matricula")
        }),
        ("Información Personal", {
            "fields": ("fecha_nacimiento", "edad", "curp", "rfc", "telefono", "ocupacion")
        }),
        ("Auditoría", {
            "fields": ("creation", "update"),
            "classes": ("collapse",)
        }),
    )

    @admin.display(description="Nombre Completo", ordering="user__first_name")
    def get_full_name(self, obj):
        return f"{obj.user.first_name} {obj.user.last_name}"


@admin.register(Maestros)
class MaestrosAdmin(admin.ModelAdmin):
    list_display = ("id_trabajador", "get_full_name", "area_investigacion", "cubiculo", "telefono")
    search_fields = ("id_trabajador", "user__first_name", "user__last_name", "area_investigacion")
    list_filter = ("area_investigacion",)
    readonly_fields = ("creation", "update")

    fieldsets = (
        ("Usuario y Trabajador", {
            "fields": ("user", "id_trabajador")
        }),
        ("Perfil Académico", {
            "fields": ("area_investigacion", "cubiculo", "materias_json")
        }),
        ("Datos Personales", {
            "fields": ("rfc", "fecha_nacimiento", "edad", "telefono")
        }),
        ("Auditoría", {
            "fields": ("creation", "update"),
            "classes": ("collapse",)
        }),
    )

    @admin.display(description="Nombre Completo", ordering="user__first_name")
    def get_full_name(self, obj):
        return f"{obj.user.first_name} {obj.user.last_name}"


@admin.register(Materias)
class MateriasAdmin(admin.ModelAdmin):
    # Muestra columnas clave y calcula el horario
    list_display = ("nrc", "nombre", "seccion", "programa_educativo", "get_profesor", "get_horario", "salon")
    # Buscador potente: Busca por materia o por nombre del profesor
    search_fields = ("nrc", "nombre", "profesor__user__first_name", "profesor__user__last_name", "salon")
    # Filtros muy útiles para gestión escolar
    list_filter = ("programa_educativo", "seccion", "creditos")
    readonly_fields = ("creation", "update")
    ordering = ("nrc",)

    fieldsets = (
        ("Identificación de la Materia", {
            "fields": ("nrc", "nombre", "programa_educativo", "creditos")
        }),
        ("Logística", {
            "fields": ("profesor", "seccion", "salon")
        }),
        ("Horario y Días", {
            "fields": (("hora_inicio", "hora_fin"), "dias_json"),
            "description": "El formato de días debe ser un JSON válido."
        }),
        ("Auditoría", {
            "fields": ("creation", "update"),
            "classes": ("collapse",)
        }),
    )

    @admin.display(description="Profesor Asignado", ordering="profesor__user__first_name")
    def get_profesor(self, obj):
        if obj.profesor:
            return f"{obj.profesor.user.first_name} {obj.profesor.user.last_name}"
        return "--- Sin Asignar ---"

    @admin.display(description="Horario")
    def get_horario(self, obj):
        if obj.hora_inicio and obj.hora_fin:
            return f"{obj.hora_inicio.strftime('%H:%M')} - {obj.hora_fin.strftime('%H:%M')}"
        return "Sin horario"