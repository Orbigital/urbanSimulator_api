# pyrefly: ignore [missing-import]
from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import List, Any
from datetime import datetime
from typing import Optional
import json
from src.models.simulation import TipoZonaEnum

class ZonaMunicipioSchema(BaseModel):
    id: int
    nombre_zona: str
    tipo_zona: TipoZonaEnum
    factor_consumo: float
    coordenadas: Any

    @field_validator("coordenadas", mode="before")
    @classmethod
    def parse_coordenadas(cls, v):
        if isinstance(v, str):
            try:
                return json.loads(v)
            except:
                return v
        return v

    class Config:
        from_attributes = True

class ZonaCreateSchema(BaseModel):
    nombre_zona: str = Field(..., min_length=3, max_length=150)
    tipo_zona: TipoZonaEnum
    factor_consumo: float = Field(..., gt=0)
    id_municipio: int = Field(..., gt=0)
    coordenadas: Any

class ZonaResponseSchema(BaseModel):
    id: int
    nombre_zona: str
    tipo_zona: TipoZonaEnum
    factor_consumo: float
    id_municipio: int
    coordenadas: Any

    @field_validator("coordenadas", mode="before")
    @classmethod
    def parse_coordenadas(cls, v):
        if isinstance(v, str):
            try:
                return json.loads(v)
            except:
                return v
        return v

    model_config = ConfigDict(from_attributes=True)

class MunicipioResponseSchema(BaseModel):
    id: int
    nombre: str
    poblacion_actual: int
    tasa_crecimiento: float
    capacidad_hidrica_max: float
    consumo_actual: float
    zonas: List[ZonaMunicipioSchema] = []

    class Config:
        from_attributes = True

class MunicipioCreateSchema(BaseModel):
    nombre: str = Field(..., min_length=3, max_length=100)
    poblacion_actual: int = Field(..., gt=0)
    tasa_crecimiento: float = Field(..., ge=0)
    capacidad_hidrica_max: float = Field(..., gt=0)
    consumo_actual: float = Field(..., ge=0)

class SimulationBase(BaseModel):
    project_name: str = Field(..., min_length=3, max_length=100)
    municipality_id: int = Field(..., gt=0)
    housing_units: int = Field(..., gt=0)
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)

class SimulationCreate(SimulationBase):
    pass

class SimulationResult(BaseModel): 
    id: int
    project_name: str = Field(validation_alias="nombre_proyecto")
    municipality_id: int = Field(validation_alias="id_municipio")
    housing_units: int = Field(validation_alias="numero_viviendas")
    estimated_inhabitants: int = Field(validation_alias="habitantes_estimados")
    calculated_water_impact: float = Field(validation_alias="impacto_hidrico_calculado")
    latitude: float 
    longitude: float
    created_at: datetime = Field(validation_alias="fecha_creacion")

    model_config = ConfigDict(from_attributes=True)