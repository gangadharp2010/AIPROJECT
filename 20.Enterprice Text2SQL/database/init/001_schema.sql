CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE sites (
 site_id BIGSERIAL PRIMARY KEY, site_code VARCHAR(30) UNIQUE NOT NULL,
 site_name VARCHAR(150) NOT NULL, region VARCHAR(80) NOT NULL,
 country VARCHAR(80) NOT NULL, created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TABLE assets (
 asset_id BIGSERIAL PRIMARY KEY, site_id BIGINT NOT NULL REFERENCES sites(site_id),
 asset_tag VARCHAR(50) UNIQUE NOT NULL, asset_name VARCHAR(150) NOT NULL,
 asset_type VARCHAR(80) NOT NULL, commissioned_at DATE,
 status VARCHAR(30) NOT NULL CHECK (status IN ('ACTIVE','INACTIVE','MAINTENANCE'))
);
CREATE TABLE devices (
 device_id BIGSERIAL PRIMARY KEY, asset_id BIGINT NOT NULL REFERENCES assets(asset_id),
 device_name VARCHAR(150) NOT NULL, device_type VARCHAR(80) NOT NULL,
 serial_number VARCHAR(80) UNIQUE NOT NULL,
 status VARCHAR(30) NOT NULL CHECK (status IN ('ONLINE','OFFLINE','DEGRADED')),
 last_seen_at TIMESTAMPTZ, firmware_version VARCHAR(40)
);
CREATE TABLE sensors (
 sensor_id BIGSERIAL PRIMARY KEY, device_id BIGINT NOT NULL REFERENCES devices(device_id),
 sensor_name VARCHAR(120) NOT NULL, metric_name VARCHAR(80) NOT NULL,
 unit VARCHAR(30) NOT NULL, is_enabled BOOLEAN NOT NULL DEFAULT TRUE
);
CREATE TABLE telemetry_readings (
 reading_id BIGSERIAL PRIMARY KEY, sensor_id BIGINT NOT NULL REFERENCES sensors(sensor_id),
 recorded_at TIMESTAMPTZ NOT NULL, numeric_value NUMERIC(14,4),
 quality VARCHAR(20) NOT NULL DEFAULT 'GOOD'
);
CREATE TABLE events (
 event_id BIGSERIAL PRIMARY KEY, device_id BIGINT NOT NULL REFERENCES devices(device_id),
 event_type VARCHAR(80) NOT NULL,
 severity VARCHAR(20) NOT NULL CHECK (severity IN ('INFO','WARNING','CRITICAL')),
 message TEXT NOT NULL, occurred_at TIMESTAMPTZ NOT NULL,
 acknowledged BOOLEAN NOT NULL DEFAULT FALSE
);
CREATE TABLE schema_documents (
 document_id BIGSERIAL PRIMARY KEY, source_key TEXT UNIQUE NOT NULL,
 content TEXT NOT NULL, metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
 embedding VECTOR(1536), updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_assets_site ON assets(site_id);
CREATE INDEX idx_devices_asset ON devices(asset_id);
CREATE INDEX idx_sensors_device ON sensors(device_id);
CREATE INDEX idx_telemetry_sensor_time ON telemetry_readings(sensor_id, recorded_at DESC);
CREATE INDEX idx_events_device_time ON events(device_id, occurred_at DESC);
CREATE INDEX idx_events_severity_time ON events(severity, occurred_at DESC);
CREATE INDEX idx_schema_docs_embedding ON schema_documents USING hnsw (embedding vector_cosine_ops);
