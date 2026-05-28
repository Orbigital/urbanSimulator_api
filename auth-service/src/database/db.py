from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy import text
from config import settings

DATABASE_URL = settings.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://")

engine = create_async_engine(
    DATABASE_URL, 
    echo=False, 
    future=True,
    connect_args={
        "ssl": "require",
        "server_settings": {
            "search_path": "auth_service"
        }
    }
)

async_session = async_sessionmaker(engine, expire_on_commit=False)

async def get_db():
    """
    Middleware de conexión (Dependencia para FastAPI).
    Abre una conexión limpia por cada petición y la cierra al terminar.
    """
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()
            
async def verify_connection():
    """Verifica la conexión a la BD al iniciar la aplicación"""
    try:
        async with async_session() as session:
            await session.execute(text("SELECT 1"))
        print("✅ [DB] Conexión inicial exitosa a la base de datos (auth_service).")
    except Exception as e:
        print(f"❌ [DB] Error crítico al conectar a la base de datos: {e}")