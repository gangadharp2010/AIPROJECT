INSERT INTO sites(site_code,site_name,region,country) VALUES
('BLR-01','Bengaluru Campus','South','India'),('PUN-01','Pune Manufacturing','West','India'),
('HYD-01','Hyderabad Office','South','India'),('DEL-01','Delhi Operations','North','India'),
('SIN-01','Singapore Hub','APAC','Singapore');

INSERT INTO assets(site_id,asset_tag,asset_name,asset_type,commissioned_at,status)
SELECT s.site_id,x.asset_tag,x.asset_name,x.asset_type,x.commissioned_at::date,x.status
FROM (VALUES
('BLR-01','AHU-BLR-001','Bengaluru AHU 1','HVAC','2022-04-01','ACTIVE'),
('BLR-01','CH-BLR-001','Bengaluru Chiller 1','CHILLER','2021-08-15','ACTIVE'),
('BLR-01','PUMP-BLR-001','Bengaluru Pump 1','PUMP','2023-02-10','ACTIVE'),
('PUN-01','AHU-PUN-001','Pune AHU 1','HVAC','2022-06-01','ACTIVE'),
('PUN-01','CH-PUN-001','Pune Chiller 1','CHILLER','2020-11-20','MAINTENANCE'),
('HYD-01','AHU-HYD-001','Hyderabad AHU 1','HVAC','2023-01-12','ACTIVE'),
('HYD-01','PUMP-HYD-001','Hyderabad Pump 1','PUMP','2023-03-12','ACTIVE'),
('DEL-01','AHU-DEL-001','Delhi AHU 1','HVAC','2021-09-10','ACTIVE'),
('SIN-01','CH-SIN-001','Singapore Chiller 1','CHILLER','2022-12-01','ACTIVE'),
('SIN-01','PUMP-SIN-001','Singapore Pump 1','PUMP','2024-01-01','INACTIVE')
) x(site_code,asset_tag,asset_name,asset_type,commissioned_at,status)
JOIN sites s ON s.site_code=x.site_code;

INSERT INTO devices(asset_id,device_name,device_type,serial_number,status,last_seen_at,firmware_version)
SELECT a.asset_id,x.device_name,x.device_type,x.serial_number,x.status,
       NOW()-x.minutes_ago*INTERVAL '1 minute',x.firmware
FROM (VALUES
('AHU-BLR-001','BLR AHU Controller','CONTROLLER','SN-BLR-001','ONLINE',2,'2.4.1'),
('AHU-BLR-001','BLR Air Sensor','SENSOR_GATEWAY','SN-BLR-002','ONLINE',3,'2.4.1'),
('CH-BLR-001','BLR Chiller Controller','CONTROLLER','SN-BLR-003','DEGRADED',25,'2.3.8'),
('PUMP-BLR-001','BLR Pump Controller','CONTROLLER','SN-BLR-004','ONLINE',1,'2.4.1'),
('AHU-PUN-001','Pune AHU Controller','CONTROLLER','SN-PUN-001','ONLINE',4,'2.4.1'),
('CH-PUN-001','Pune Chiller Controller','CONTROLLER','SN-PUN-002','OFFLINE',900,'2.2.9'),
('AHU-HYD-001','Hyderabad AHU Controller','CONTROLLER','SN-HYD-001','ONLINE',2,'2.4.1'),
('PUMP-HYD-001','Hyderabad Pump Controller','CONTROLLER','SN-HYD-002','ONLINE',5,'2.4.0'),
('AHU-DEL-001','Delhi AHU Controller','CONTROLLER','SN-DEL-001','DEGRADED',40,'2.3.8'),
('CH-SIN-001','Singapore Chiller Controller','CONTROLLER','SN-SIN-001','ONLINE',1,'2.4.1'),
('PUMP-SIN-001','Singapore Pump Controller','CONTROLLER','SN-SIN-002','OFFLINE',1500,'2.2.9')
) x(asset_tag,device_name,device_type,serial_number,status,minutes_ago,firmware)
JOIN assets a ON a.asset_tag=x.asset_tag;

INSERT INTO sensors(device_id,sensor_name,metric_name,unit)
SELECT d.device_id,x.sensor_name,x.metric_name,x.unit
FROM (VALUES
('SN-BLR-001','Supply Air Temperature','temperature','C'),
('SN-BLR-001','Fan Speed','fan_speed','rpm'),
('SN-BLR-002','Humidity','humidity','percent'),
('SN-BLR-003','Chiller Water Temperature','temperature','C'),
('SN-BLR-004','Motor Vibration','vibration','mm_s'),
('SN-PUN-001','Supply Air Temperature','temperature','C'),
('SN-PUN-002','Chiller Water Temperature','temperature','C'),
('SN-HYD-001','Supply Air Temperature','temperature','C'),
('SN-HYD-002','Motor Vibration','vibration','mm_s'),
('SN-DEL-001','Supply Air Temperature','temperature','C'),
('SN-SIN-001','Chiller Water Temperature','temperature','C'),
('SN-SIN-002','Motor Vibration','vibration','mm_s')
) x(serial_number,sensor_name,metric_name,unit)
JOIN devices d ON d.serial_number=x.serial_number;

INSERT INTO telemetry_readings(sensor_id,recorded_at,numeric_value,quality)
SELECT s.sensor_id,t.ts,
 CASE s.metric_name WHEN 'temperature' THEN 18+random()*12
 WHEN 'humidity' THEN 35+random()*35 WHEN 'fan_speed' THEN 700+random()*900
 ELSE random()*8 END,
 CASE WHEN random()<0.02 THEN 'SUSPECT' ELSE 'GOOD' END
FROM sensors s
CROSS JOIN generate_series(NOW()-INTERVAL '7 days',NOW(),INTERVAL '1 hour') t(ts);

INSERT INTO events(device_id,event_type,severity,message,occurred_at,acknowledged)
SELECT d.device_id,x.event_type,x.severity,x.message,NOW()-x.hours_ago*INTERVAL '1 hour',x.acknowledged
FROM (VALUES
('SN-BLR-003','temperatureThreshold','CRITICAL','Chiller temperature exceeded threshold',2,FALSE),
('SN-BLR-003','deviceDisconnected','WARNING','Intermittent device connectivity',8,TRUE),
('SN-PUN-002','deviceDisconnected','CRITICAL','Device is not reporting',15,FALSE),
('SN-DEL-001','sensorAnomaly','WARNING','Temperature reading outside expected range',5,FALSE),
('SN-HYD-001','temperatureThreshold','WARNING','Supply air temperature is elevated',12,TRUE),
('SN-SIN-002','deviceDisconnected','CRITICAL','Pump controller is offline',30,FALSE),
('SN-BLR-001','fanError','WARNING','Fan speed fluctuation detected',20,TRUE),
('SN-PUN-001','networkIssue','INFO','Network latency returned to normal',45,TRUE)
) x(serial_number,event_type,severity,message,hours_ago,acknowledged)
JOIN devices d ON d.serial_number=x.serial_number;

-- Local-only development role. Replace with managed database roles in Azure.
DO $$
BEGIN
 IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname='text2sql_reader') THEN
  CREATE ROLE text2sql_reader LOGIN PASSWORD 'local_reader_password';
 END IF;
END $$;
GRANT CONNECT ON DATABASE enterprise_analytics TO text2sql_reader;
GRANT USAGE ON SCHEMA public TO text2sql_reader;
GRANT SELECT ON sites,assets,devices,sensors,telemetry_readings,events,schema_documents TO text2sql_reader;
