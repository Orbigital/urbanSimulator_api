import json
import os
import sys
# pyrefly: ignore [missing-import]
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

# pyrefly: ignore [missing-import]
from src.database.database import SessionLocal
# pyrefly: ignore [missing-import]
from src.models.simulation import Municipality

def seed_data():
    db = SessionLocal()
    # Usamos una ruta relativa al archivo para evitar errores de "File Not Found"
    json_path = os.path.join(os.path.dirname(__file__), 'data.json')
    
    try:
        with open(json_path, encoding='utf-8') as f:
            data = json.load(f)
            for item in data:
                # Opcional: Evitar duplicados si ejecutas el script varias veces
                exists = db.query(Municipality).filter(Municipality.nombre == item['name']).first()
                if not exists:
                    mun = Municipality(
                        nombre=item['name'],
                        poblacion_actual=item['population'],
                        capacidad_hidrica_max=item['water_capacity'],
                        consumo_actual=item['current_usage']
                    )
                    db.add(mun)
            db.commit()
        print("¡Base de datos poblada con éxito!")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    seed_data()