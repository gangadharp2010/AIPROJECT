BUSINESS_KNOWLEDGE = [
    {
        "key": "metric:critical_event_count",
        "content": (
            "Critical event count means COUNT(*) from public.events where "
            "severity = 'CRITICAL'. Use occurred_at for event time. "
            "Join events.device_id to devices.device_id, devices.asset_id "
            "to assets.asset_id, and assets.site_id to sites.site_id."
        ),
        "metadata": {"kind": "metric", "name": "critical_event_count"},
    },
    {
        "key": "metric:active_device",
        "content": (
            "An online device has public.devices.status = 'ONLINE'. "
            "Device freshness is measured with last_seen_at."
        ),
        "metadata": {"kind": "metric", "name": "active_device"},
    },
    {
        "key": "metric:average_temperature",
        "content": (
            "Average temperature is AVG(telemetry_readings.numeric_value) for "
            "sensors.metric_name = 'temperature'. Join telemetry_readings.sensor_id "
            "to sensors.sensor_id, sensors.device_id to devices.device_id, "
            "devices.asset_id to assets.asset_id, assets.site_id to sites.site_id. "
            "Use telemetry_readings.recorded_at for time filtering and quality='GOOD'."
        ),
        "metadata": {"kind": "metric", "name": "average_temperature"},
    },
    {
        "key": "relationship:enterprise_domain",
        "content": (
            "Relationships: sites.site_id=assets.site_id; assets.asset_id=devices.asset_id; "
            "devices.device_id=sensors.device_id; sensors.sensor_id=telemetry_readings.sensor_id; "
            "devices.device_id=events.device_id."
        ),
        "metadata": {"kind": "relationship", "name": "enterprise_domain"},
    },
]
