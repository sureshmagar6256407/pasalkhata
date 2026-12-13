from pydantic import BaseModel, EmailStr, field_validator

class UserRegister(BaseModel):
    shop_name: str
    email: EmailStr
    password: str

    @field_validator("shop_name")
    @classmethod
    def shop_name_must_not_be_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Shop name cannot be empty")
        return v.strip()

    @field_validator("password")
    @classmethod
    def password_must_not_be_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Password cannot be empty")
        return v

class UserLogin(BaseModel):
    email: EmailStr
    password: str

    @field_validator("password")
    @classmethod
    def password_must_not_be_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Password cannot be empty")
        return v
