from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from src.schemas.authSchema import UserRegisterInput, UserLoginInput
from src.middleware.token import hash_password, verify_password, create_access_token

async def register_user(user_data: UserRegisterInput, db: AsyncSession):
    query_check = text("SELECT id FROM users WHERE email = :email")
    result_check = await db.execute(query_check, {"email": user_data.email})
    if result_check.fetchone():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="El email ya está registrado"
        )
    
    target_role = user_data.role if user_data.role else "Administrador"
    
    query_role = text("SELECT id FROM roles WHERE name = :role_name")
    result_role = await db.execute(query_role, {"role_name": target_role})
    role = result_role.fetchone()
    
    if not role:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error de configuración del sistema: El rol '{target_role}' no existe en la BD"
        )
    role_id = role[0]

    hashed_password = hash_password(user_data.password)
    
    query_insert = text("""
        INSERT INTO users (id, email, password, name, "roleId", "createdAt", "updatedAt") 
        VALUES (gen_random_uuid(), :email, :password, :name, :role_id, NOW(), NOW())
    """)
    
    await db.execute(query_insert, {
        "email": user_data.email,
        "password": hashed_password,
        "name": user_data.name,
        "role_id": role_id
    })
    
    await db.commit()
    
    return {"message": "Usuario creado exitosamente"}

async def login_user(credentials: UserLoginInput, db: AsyncSession):
    query_user = text("""
        SELECT u.id, u.email, u.password, r.name as role_name 
        FROM users u
        JOIN roles r ON u."roleId" = r.id
        WHERE u.email = :email
    """)
    
    result = await db.execute(query_user, {"email": credentials.email})
    user = result.mappings().first()
    
    if not user or not verify_password(credentials.password, user["password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="Credenciales incorrectas"
        )
    
    token_data = {
        "sub": str(user["id"]), 
        "email": user["email"], 
        "role": user["role_name"]
    }
    access_token = create_access_token(data=token_data)
    
    return {"access_token": access_token, "token_type": "bearer"}


def get_profile_info(current_user: dict):
    """
    Controlador puro para obtener el perfil.
    Mantiene la misma firma limpia de antes.
    """
    return {"user": current_user}