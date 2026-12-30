from pydantic import BaseModel, EmailStr, field_validator
import re
from typing import Optional

from datetime import date
from typing import Literal, Optional
from pydantic import BaseModel, EmailStr, Field, field_validator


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







class CustomerCreate(BaseModel):
    name: str
    phone: str
    address: Optional[str] = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("Customer name cannot be empty")
        return cleaned

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        cleaned = v.strip()
        if not re.fullmatch(r"[0-9+\-\s]{7,20}", cleaned):
            raise ValueError("Invalid phone number")
        return cleaned

    @field_validator("address")
    @classmethod
    def validate_address(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        cleaned = v.strip()
        return cleaned if cleaned else None


class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("Customer name cannot be empty")
        return cleaned

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        cleaned = v.strip()
        if not re.fullmatch(r"[0-9+\-\s]{7,20}", cleaned):
            raise ValueError("Invalid phone number")
        return cleaned

    @field_validator("address")
    @classmethod
    def validate_address(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        cleaned = v.strip()
        return cleaned if cleaned else None


class TransactionCreate(BaseModel):
    customer_id: int
    type: Literal["udharo", "payment"]
    amount: float = Field(gt=0)
    note: Optional[str] = None
    txn_date: Optional[date] = None

    @field_validator("note")
    @classmethod
    def validate_note(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        cleaned = v.strip()
        return cleaned if cleaned else None


class TransactionUpdate(BaseModel):
    type: Optional[Literal["udharo", "payment"]] = None
    amount: Optional[float] = Field(default=None, gt=0)
    note: Optional[str] = None
    txn_date: Optional[date] = None

    @field_validator("note")
    @classmethod
    def validate_note(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        cleaned = v.strip()
        return cleaned if cleaned else None