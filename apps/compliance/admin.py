from django.contrib import admin

from apps.compliance.models import DataAccessLog, RetentionPolicy


@admin.register(RetentionPolicy)
class RetentionPolicyAdmin(admin.ModelAdmin):
    list_display = ('name', 'model_name', 'retention_days', 'delete_media', 'is_active', 'last_run')
    list_filter = ('is_active', 'delete_media')
    search_fields = ('name', 'model_name')


@admin.register(DataAccessLog)
class DataAccessLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action', 'resource_type', 'resource_id', 'ip_address', 'timestamp')
    list_filter = ('action', 'resource_type')
    search_fields = ('resource_type', 'resource_id')
    raw_id_fields = ('user',)
    readonly_fields = ('timestamp',)
