from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from ..auth import get_current_user
from ..database import get_db_connection
from ..schemas import CustomerCreate, CustomerUpdate

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.get("")
def list_customers(
    search: Optional[str] = Query(default=None),
    current_user: dict = Depends(get_current_user),
):
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(as_dict=True)

        if search and search.strip():
            pattern = f"%{search.strip()}%"
            cursor.execute(
                """
                SELECT id, user_id, name, phone, address, created_at
                FROM customers
                WHERE user_id = %s AND (name LIKE %s OR phone LIKE %s)
                ORDER BY id DESC
                """,
                (current_user["user_id"], pattern, pattern),
            )
        else:
            cursor.execute(
                """
                SELECT id, user_id, name, phone, address, created_at
                FROM customers
                WHERE user_id = %s
                ORDER BY id DESC
                """,
                (current_user["user_id"],),
            )

        rows = cursor.fetchall()
        return {"customers": rows}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch customers: {str(e)}")
    finally:
        if conn:
            conn.close()


@router.post("", status_code=status.HTTP_201_CREATED)
def create_customer(
    customer: CustomerCreate,
    current_user: dict = Depends(get_current_user),
):
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(as_dict=True)

        cursor.execute(
            """
            INSERT INTO customers (user_id, name, phone, address)
            OUTPUT INSERTED.id, INSERTED.user_id, INSERTED.name, INSERTED.phone, INSERTED.address, INSERTED.created_at
            VALUES (%s, %s, %s, %s)
            """,
            (current_user["user_id"], customer.name, customer.phone, customer.address),
        )
        created = cursor.fetchone()
        conn.commit()
        return {"message": "Customer created successfully", "customer": created}
    except HTTPException:
        raise
    except Exception as e:
        if conn:
            conn.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create customer: {str(e)}")
    finally:
        if conn:
            conn.close()


@router.put("/{customer_id}")
def update_customer(
    customer_id: int,
    customer: CustomerUpdate,
    current_user: dict = Depends(get_current_user),
):
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(as_dict=True)

        cursor.execute(
            "SELECT id, name, phone, address FROM customers WHERE id = %s AND user_id = %s",
            (customer_id, current_user["user_id"]),
        )
        existing = cursor.fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Customer not found")

        new_name = customer.name if customer.name is not None else existing["name"]
        new_phone = customer.phone if customer.phone is not None else existing["phone"]
        new_address = customer.address if customer.address is not None else existing["address"]

        cursor.execute(
            """
            UPDATE customers
            SET name = %s, phone = %s, address = %s
            OUTPUT INSERTED.id, INSERTED.user_id, INSERTED.name, INSERTED.phone, INSERTED.address, INSERTED.created_at
            WHERE id = %s AND user_id = %s
            """,
            (new_name, new_phone, new_address, customer_id, current_user["user_id"]),
        )
        updated = cursor.fetchone()
        conn.commit()
        return {"message": "Customer updated successfully", "customer": updated}
    except HTTPException:
        raise
    except Exception as e:
        if conn:
            conn.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to update customer: {str(e)}")
    finally:
        if conn:
            conn.close()


@router.delete("/{customer_id}")
def delete_customer(
    customer_id: int,
    current_user: dict = Depends(get_current_user),
):
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(as_dict=True)

        cursor.execute(
            "SELECT id FROM customers WHERE id = %s AND user_id = %s",
            (customer_id, current_user["user_id"]),
        )
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="Customer not found")

        cursor.execute(
            "DELETE FROM customers WHERE id = %s AND user_id = %s",
            (customer_id, current_user["user_id"]),
        )
        conn.commit()
        return {"message": "Customer deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        if conn:
            conn.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to delete customer: {str(e)}")
    finally:
        if conn:
            conn.close()