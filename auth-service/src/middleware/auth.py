from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from src.database.db import get_db
from src.middleware.token import decode_access_token

security = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> dict:
    token = credentials.credentials
    payload = decode_access_token(token)
    
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id = payload.get("sub")

    query = text("""
        SELECT u.id, u.email, r.name as role_name 
        FROM users u
        JOIN roles r ON u."roleId" = r.id
        WHERE u.id = :user_id
    """)
    
    result = await db.execute(query, {"user_id": user_id})
    user = result.mappings().first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario no encontrado en el sistema",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return {
        "id": str(user["id"]),
        "email": user["email"],
        "role": user["role_name"]
    }

def check_admin_role(current_user: dict = Depends(get_current_user)):
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permisos para realizar esta acción"
        )
    return current_user

def require_permission(required_permission: str):
    async def permission_checker(
        current_user: dict = Depends(get_current_user),
        db: AsyncSession = Depends(get_db)
    ):
        query = text("""
            SELECT p.name 
            FROM role_permissions rp
            JOIN roles r ON rp."roleId" = r.id
            JOIN permissions p ON rp."permissionId" = p.id
            WHERE r.name = :role_name AND p.name = :permission_name
        """)
        
        result = await db.execute(query, {
            "role_name": current_user["role"],
            "permission_name": required_permission
        })
        
        if not result.fetchone():
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"No tienes el permiso requerido: '{required_permission}'"
            )
            
        return current_user

    return permission_checker