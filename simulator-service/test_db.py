from sqlalchemy import create_engine, inspect
import os
from dotenv import load_dotenv

load_dotenv()
database_url = os.getenv("DATABASE_URL")

try:
    engine = create_engine(database_url)
    inspector = inspect(engine)
    
    print("\n================ INSPECCIÓN DE BASE DE DATOS ================")
    # 1. Ver qué esquemas existen en esa URL de Render
    schemas = inspector.get_schema_names()
    print(f"👉 Esquemas disponibles en la BD: {schemas}")
    
    # 2. Ver qué tablas hay dentro del esquema específico
    if "simulator_service" in schemas:
        tables = inspector.get_table_names(schema="simulator_service")
        print(f"✅ Tablas encontradas en 'simulator_service': {tables}")
    else:
        print("❌ ALERTA: El esquema 'simulator_service' NO existe en esta BD.")
    print("=============================================================\n")
    
except Exception as e:
    print(f"❌ Error al inspeccionar la BD: {e}")