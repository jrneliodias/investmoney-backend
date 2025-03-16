# inquiries/services/configuration_service.py
from inquiries.models import RiskAnalysisConfig
from django.core.cache import cache
from django.conf import settings

from inquiries.serializers.risk_analysis_config_serializer import RiskAnalysisConfigSerializer


class RiskAnalysisSetupService:
    """Service for managing risk analysis configurations"""

    CACHE_TIMEOUT = getattr(
        settings, 'CONFIG_CACHE_TIMEOUT', 10)  # 5 minutes default

    @classmethod
    def get_config(cls, name, default=None):
        """
        Get a configuration value by name
        Uses cache to avoid frequent database queries
        """
        cache_key = f"risk_config_{name}"
        value = cache.get(cache_key)

        if value is None:
            try:
                config = RiskAnalysisConfig.objects.get(name=name)
                value = config.value
                cache.set(cache_key, value, cls.CACHE_TIMEOUT)
            except RiskAnalysisConfig.DoesNotExist:
                value = default

        return value

    @classmethod
    def get_latest_config(cls):
        """Get all configurations as a dictionary"""
        configs = RiskAnalysisConfig.objects.order_by('-updated_at').first()
        if not configs:
            raise RiskAnalysisConfig.DoesNotExist(
                "No configuration found")

        serializer = RiskAnalysisConfigSerializer(configs)
        return serializer.data

    @classmethod
    def set_config(cls, name, value, description=None):
        """Set a configuration value"""
        config, created = RiskAnalysisConfig.objects.update_or_create(
            name=name,
            defaults={'value': value, 'description': description}
        )

        # Update cache
        cache_key = f"risk_config_{name}"
        cache.set(cache_key, value, cls.CACHE_TIMEOUT)

        return config

    @classmethod
    def clear_cache(cls):
        """Clear all configuration cache"""
        configs = RiskAnalysisConfig.objects.all()
        for config in configs:
            cache_key = f"risk_config_{config.updated_at}"
            cache.delete(cache_key)
