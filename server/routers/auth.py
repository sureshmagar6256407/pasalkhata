from fastapi import APIRouter, HTTPException, status
from ..database import get_db_connection
from ..schemas import UserRegister, UserLogin
from ..auth import hash_password, verify_password, create_access_token

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", status_code=status.HTTP_201_CREATED)
def register_user(user: UserRegister):
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(as_dict=True)
        
        cursor.execute("SELECT id FROM users WHERE email = %s", (user.email,))
        if cursor.fetchone():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email is already registered"
            )
        
        hashed_pw = hash_password(user.password)
        cursor.execute(
            "INSERT INTO users (shop_name, email, password_hash)OUTPUT INSERTED.* VALUES (%s, %s, %s)",
            (user.shop_name, user.email, hashed_pw)
        )
        conn.commit()
        return {"message": "Shop registered successfully"}
    
    except HTTPException:
        raise
    except Exception as e:
        if conn:
            conn.rollback()
        raise HTTPException(status_code=500, detail=f"Registration error: {str(e)}")
    finally:
        if conn:
            conn.close()

@router.post("/login")
def login_user(user: UserLogin):
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(as_dict=True)
        cursor.execute(
            "SELECT id, shop_name, email, password_hash FROM users WHERE email = %s",
            (user.email,)
        )
        db_user = cursor.fetchone()
        
        if not db_user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )

        hashed_password = db_user.get("password_hash")
        if not isinstance(hashed_password, str) or not verify_password(user.password, hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        access_token = create_access_token(
            data={"sub": db_user["email"], "user_id": db_user["id"]}
        )
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "shop_name": db_user["shop_name"]
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Login error: {str(e)}")
    finally:
        if conn:
            conn.close()
