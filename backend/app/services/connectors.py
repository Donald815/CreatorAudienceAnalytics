from app.config import get_settings
from app.connectors.demo_connector import DemoAnalyticsConnector
from app.connectors.ga4_connector import GA4AnalyticsConnector


def get_connector():
    settings = get_settings()
    if settings.sync_source.lower() == "ga4":
        return GA4AnalyticsConnector()
    return DemoAnalyticsConnector()
