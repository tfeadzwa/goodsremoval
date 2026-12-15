from django.contrib import admin

from .models import Asset, Organization, RelocationEvent


@admin.register(Organization)
class CampusAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


class ReadOnlyRecordAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Asset)
class RelocationAdmin(ReadOnlyRecordAdmin):
    list_display = ("id", "name", "serial", "source", "destination", "status", "date_created")
    list_filter = ("status", "source", "destination")
    list_select_related = ("source", "destination")
    search_fields = ("name", "serial", "requester_name")


@admin.register(RelocationEvent)
class RelocationEventAdmin(ReadOnlyRecordAdmin):
    list_display = ("asset", "action", "actor_name", "campus_name", "occurred_at")
    list_filter = ("action",)
    list_select_related = ("asset",)
    search_fields = ("actor_name", "actor_ec")
