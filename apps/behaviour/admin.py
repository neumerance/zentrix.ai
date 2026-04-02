from django.contrib import admin

from apps.behaviour.models import BehaviourRule, ROIZone


class BehaviourRuleInline(admin.TabularInline):
    model = BehaviourRule
    extra = 0


@admin.register(ROIZone)
class ROIZoneAdmin(admin.ModelAdmin):
    list_display = ('name', 'camera', 'zone_type', 'is_active', 'created_at')
    list_filter = ('zone_type', 'is_active')
    search_fields = ('name',)
    raw_id_fields = ('camera',)
    inlines = [BehaviourRuleInline]


@admin.register(BehaviourRule)
class BehaviourRuleAdmin(admin.ModelAdmin):
    list_display = ('zone', 'rule_type', 'alert_priority', 'is_active', 'created_at')
    list_filter = ('rule_type', 'alert_priority', 'is_active')
    raw_id_fields = ('zone',)
