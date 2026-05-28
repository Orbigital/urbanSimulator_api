# pyrefly: ignore [missing-import]
import enum
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, func, Enum
from sqlalchemy.orm import relationship
from src.database.database import Base

class TipoZonaEnum(str, enum.Enum):
    RESIDENTIAL = "RESIDENTIAL"
    COMMERCIAL = "COMMERCIAL"
    INDUSTRIAL = "INDUSTRIAL"

class Municipality(Base):
    __tablename__ = "municipios"
    __table_args__ = {"schema": "simulator_service"}

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    poblacion_actual = Column(Integer, nullable=False)
    tasa_crecimiento = Column(Float, nullable=False)
    capacidad_hidrica_max = Column(Float, nullable=False)
    consumo_actual = Column(Float, nullable=False)

    zonas = relationship("ZonaMunicipio", back_populates="municipio", cascade="all, delete-orphan")

    proyectos = relationship("SimulationProject", back_populates="municipio")

class ZonaMunicipio(Base):
    __tablename__ = "zonas_municipio"
    __table_args__ = {"schema": "simulator_service"}

    id = Column(Integer, primary_key=True, index=True)
    id_municipio = Column(Integer, ForeignKey("simulator_service.municipios.id", ondelete="CASCADE"), nullable=False)
    nombre_zona = Column(String(150), nullable=False)
    tipo_zona = Column(Enum(TipoZonaEnum), nullable=False)
    factor_consumo = Column(Float, nullable=False)
    coordenadas = Column(String, nullable=False)

    municipio = relationship("Municipality", back_populates="zonas")

class SimulationProject(Base):
    __tablename__ = "simulation_project"
    __table_args__ = {"schema": "simulator_service"}

    id = Column(Integer, primary_key=True, index=True)
    nombre_proyecto = Column(String(100), nullable=False)
    id_municipio = Column(Integer, ForeignKey("simulator_service.municipios.id"), nullable=False)
    numero_viviendas = Column(Integer, nullable=False)
    habitantes_estimados = Column(Integer)
    impacto_hidrico_calculado = Column(Float)
    latitude = Column(Float)
    longitude = Column(Float)
    fecha_creacion = Column(DateTime, server_default=func.now())

    municipio = relationship("Municipality", back_populates="proyectos")