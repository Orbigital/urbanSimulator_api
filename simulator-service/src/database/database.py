import os
# pyrefly: ignore [missing-import]
from sqlalchemy import create_engine, text
# pyrefly: ignore [missing-import]
from sqlalchemy.orm import sessionmaker, declarative_base
# pyrefly: ignore [missing-import]
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is missing in .env file")

DATABASE_URL = DATABASE_URL.replace(
    "postgresql://",
    "postgresql+psycopg2://"
)
engine = create_engine(
    DATABASE_URL, 
    pool_pre_ping=True,
    echo=False,
    connect_args={
        "sslmode": "require"
        }
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    """
    Context manager for database sessions.
    Using 'yield' is equivalent to a 'try-finally' block 
    that ensures the connection closes after the request.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def verify_connection():
    """Verifica la conexión a la BD de forma síncrona al iniciar la aplicación"""
    try:
        # Abrimos una sesión manual con el context manager de Python
        with SessionLocal() as db:
            db.execute(text("SELECT 1"))
        print("✅ [DB] Conexión inicial exitosa a la base de datos (simulator_service).")
    except Exception as e:
        print(f"❌ [DB] Error crítico al conectar a la base de datos: {e}")