import psycopg
from app.config import settings

def admin_connect():
    return psycopg.connect(settings.admin_database_url)

def query_connect():
    return psycopg.connect(settings.query_database_url)
