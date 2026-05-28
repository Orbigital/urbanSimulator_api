# pyrefly: ignore [missing-import]
from sqlalchemy.orm import Session
from fastapi import HTTPException
import json
from src.models.simulation import SimulationProject, Municipality, ZonaMunicipio, TipoZonaEnum
from src.services.services import calculate_urban_impact, SimulationService

class SimulationController:
    @staticmethod
    def create_zone(db: Session, payload):
        coords_data = payload.coordenadas
        if isinstance(coords_data, list):
            coords_data = json.dumps(coords_data)

        nueva_zona = ZonaMunicipio(
            nombre_zona=payload.nombre_zona,
            tipo_zona=payload.tipo_zona,
            factor_consumo=payload.factor_consumo,
            id_municipio=payload.id_municipio,
            coordenadas=coords_data
        )

        db.add(nueva_zona)
        db.commit()
        db.refresh(nueva_zona)

        if isinstance(nueva_zona.coordenadas, str):
            try:
                nueva_zona.coordenadas = json.loads(nueva_zona.coordenadas)
            except Exception:
                pass
        return nueva_zona

    @staticmethod
    def update_zone(db: Session, zone_id: int, payload):
        zona_existente = db.query(ZonaMunicipio).filter(ZonaMunicipio.id == zone_id).first()
        
        if not zona_existente:
            raise HTTPException(
                status_code=404,
                detail=f"La zona con ID {zone_id} no existe en el sistema."
            )

        coords_data = payload.coordenadas
        if isinstance(coords_data, list):
            coords_data = json.dumps(coords_data)

        zona_existente.nombre_zona = payload.nombre_zona
        zona_existente.tipo_zona = payload.tipo_zona
        zona_existente.factor_consumo = payload.factor_consumo
        zona_existente.id_municipio = payload.id_municipio
        zona_existente.coordenadas = coords_data

        db.commit()
        db.refresh(zona_existente)

        if isinstance(zona_existente.coordenadas, str):
            try:
                zona_existente.coordenadas = json.loads(zona_existente.coordenadas)
            except Exception:
                pass
        return zona_existente

    @staticmethod
    def create_municipality(db: Session, payload):
        nuevo_muni = Municipality(
            nombre=payload.nombre,
            poblacion_actual=payload.poblacion_actual,
            tasa_crecimiento=payload.tasa_crecimiento,
            capacidad_hidrica_max=payload.capacidad_hidrica_max,
            consumo_actual=payload.consumo_actual
        )
        db.add(nuevo_muni)
        db.commit()
        db.refresh(nuevo_muni)
        return nuevo_muni

    @staticmethod
    def get_municipio_info(name: str, db: Session):
        municipio = SimulationService.get_municipio_by_name(db, name)
        if not municipio:
            raise HTTPException(
                status_code=404, 
                detail=f"Municipio '{name}' no encontrado en Sabana Centro"
            )

        if hasattr(municipio, 'zonas') and municipio.zonas:
            for zona in municipio.zonas:
                if isinstance(zona.coordenadas, str):
                    try:
                        zona.coordenadas = json.loads(zona.coordenadas)
                    except Exception:
                        pass

        return municipio

    @staticmethod
    def create_simulation(db: Session, payload):
        inhabitants, water_impact = calculate_urban_impact(payload.housing_units)

        db_item = SimulationProject(
            nombre_proyecto=payload.project_name,
            id_municipio=payload.municipality_id,
            numero_viviendas=payload.housing_units,
            habitantes_estimados=inhabitants,
            impacto_hidrico_calculado=water_impact,
            latitude=payload.latitude,
            longitude=payload.longitude
        )

        db.add(db_item)
        db.commit()
        db.refresh(db_item)
        return db_item

    @staticmethod
    def get_all_municipalities(db: Session):
        municipalities = db.query(Municipality).all()
        result = []
        for m in municipalities:
            result.append({
                "id": m.id,
                "nombre": m.nombre,
                "poblacion_actual": m.poblacion_actual,
                "tasa_crecimiento": m.tasa_crecimiento,
                "capacidad_hidrica_max": m.capacidad_hidrica_max,
                "consumo_actual": m.consumo_actual
            })
        return result

    @staticmethod
    def get_all_simulations(db: Session):
        try:
            simulations = db.query(SimulationProject).all()
            result = []
            for s in simulations:
                result.append({
                    "id": s.id,
                    "nombre_proyecto": s.nombre_proyecto,
                    "id_municipio": s.id_municipio,
                    "numero_viviendas": s.numero_viviendas,
                    "habitantes_estimados": s.habitantes_estimados,
                    "impacto_hidrico_calculado": s.impacto_hidrico_calculado,
                    "fecha_creacion": str(s.fecha_creacion)
                })
            return result
        except Exception as e:
            print("🔥 ERROR REAL EN HISTORIAL:", e)
            return {"error": str(e)}

    @staticmethod
    def calculate_simulation(muni_name: str, units: int, zone_type: TipoZonaEnum, db: Session):
        municipio = SimulationService.get_municipio_by_name(db, muni_name)
        if not municipio:
            raise HTTPException(
                status_code=404, 
                detail="Municipio inválido"
            )
            
        resultado = SimulationService.run_simulation(municipio, units, zone_type)
        return resultado

    @staticmethod
    def get_municipality_stats(name: str):
        return {
            "municipality": name,
            "alert_density": "High",
            "household_factor": 2.77
        }