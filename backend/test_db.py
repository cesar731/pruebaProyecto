from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError

DATABASE_URL = "postgresql://postgres:Viaggio2025!@db.dpnapqlaprjiiojcogrf.supabase.co:5432/postgres"

engine = create_engine(DATABASE_URL)

try:
    with engine.connect() as conn:
        print("✅ CONEXIÓN EXITOSA A SUPABASE")
except OperationalError as e:
    print("❌ ERROR DE CONEXIÓN:")
    print(str(e))