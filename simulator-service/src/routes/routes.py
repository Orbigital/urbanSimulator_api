# pyrefly: ignore [missing-import]
from fastapi import APIRouter, Depends
# pyrefly: ignore [missing-import]
from sqlalchemy.orm import Session
from src.database.database import get_db
from src.schemas.simulation_schema import (
    SimulationCreate, 
    SimulationResult, 
    MunicipioResponseSchema,
    ZonaCreateSchema,
    ZonaResponseSchema,
    MunicipioCreateSchema
    )
from src.controllers.simulation_controller import SimulationController
from src.models.simulation import TipoZonaEnum

router = APIRouter()

#zonas
@router.post("/zones", response_model=ZonaResponseSchema, status_code=201)
def create_zone(payload: ZonaCreateSchema, db: Session = Depends(get_db)):
    """Permite registrar nuevas zonas en la base de datos (Ej: Crear Tocancipá)"""
    return SimulationController.create_zone(db, payload)

@router.put("/zones/{zone_id}", response_model=ZonaResponseSchema)
def update_zone(zone_id: int, payload: ZonaCreateSchema, db: Session = Depends(get_db)):
    """Permite corregir zonas desfasadas o corruptas sin entrar a SQL directo"""
    return SimulationController.update_zone(db, zone_id, payload)

#municipios
@router.get("/municipalities")
def get_all_municipalities(db: Session = Depends(get_db)):
    return SimulationController.get_all_municipalities(db)

@router.get("/municipios/{name}", response_model=MunicipioResponseSchema)
def get_municipio_info(name: str, db: Session = Depends(get_db)):
    return SimulationController.get_municipio_info(name, db)

@router.post("/municipalities", status_code=201)
def create_municipality(payload: MunicipioCreateSchema, db: Session = Depends(get_db)):
    """Registra un nuevo municipio en Sabana Centro"""
    return SimulationController.create_municipality(db, payload)

#simulaciones
@router.post("/simulations", response_model=SimulationResult)
def create_simulation(payload: SimulationCreate, db: Session = Depends(get_db)):
    return SimulationController.create_simulation(db, payload)

@router.get("/simulations")
def get_simulations(db: Session = Depends(get_db)):
    return SimulationController.get_all_simulations(db)

@router.get("/simulation/run")
def calculate_simulation(
    muni_name: str, 
    units: int = 0, 
    zone_type: TipoZonaEnum = TipoZonaEnum.RESIDENTIAL, 
    db: Session = Depends(get_db)
):
    return SimulationController.calculate_simulation(muni_name, units, zone_type, db)


# --- RUTAS ESTADÍSTICAS / LEGACY ---

@router.get("/stats/{name}")
def get_stats(name: str):
    return SimulationController.get_municipality_stats(name)