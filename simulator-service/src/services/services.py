# pyrefly: ignore [missing-import]
from sqlalchemy.orm import Session
from src.models.simulation import Municipality, TipoZonaEnum

PEOPLE_PER_HOUSEHOLD = 2.77
LITERS_PER_PERSON_DAY = 150.0  
SECONDS_IN_DAY = 86400

def calculate_urban_impact(housing_units: int):
    """
    Core business logic for the simulator.
    Calculates population and water demand based on regional stats.
    """
    population = housing_units * PEOPLE_PER_HOUSEHOLD
    daily_liters = population * LITERS_PER_PERSON_DAY
    water_impact_ls = round(daily_liters / SECONDS_IN_DAY, 4)
    
    return int(population), water_impact_ls

def get_risk_level(impact: float, capacity: float):
    """
    Example of ternary operator in Python (cond ? a : b)
    Identifies if the new project exceeds a safety threshold.
    """
    return "CRITICAL" if impact > (capacity * 0.1) else "STABLE"

class SimulationService:

    @staticmethod
    def get_municipio_by_name(db: Session, name: str):
        return db.query(Municipality).filter(Municipality.nombre == name).first()

    @staticmethod
    def run_simulation(municipio: Municipality, units: int, zone_type: TipoZonaEnum):
        zona_activa = next((z for z in municipio.zonas if z.tipo_zona == zone_type), None)
        
        factor = zona_activa.factor_consumo if zona_activa else 0.15 
        
        if zone_type == TipoZonaEnum.RESIDENTIAL:
            nuevos_habitantes = units * 4
        else:
            nuevos_habitantes = 0
            
        impacto_proyecto = units * factor
        demanda_total = municipio.consumo_actual + impacto_proyecto
        balance = municipio.capacidad_hidrica_max - demanda_total
        is_viable = balance >= 0

        return {
            "estimated_inhabitants": municipio.poblacion_actual + nuevos_habitantes,
            "water_capacity": round(municipio.capacidad_hidrica_max, 2),
            "calculated_water_impact": round(demanda_total, 2),
            "water_balance": round(balance, 2),
            "is_viable": is_viable
        }