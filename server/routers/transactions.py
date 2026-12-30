from fastapi import APIRouter, Depends, HTTPException, Query, status
from datetime import date
from typing import Optional
from ..database import get_db_connection
from ..auth import get_current_user
from ..schemas import TransactionCreate, TransactionUpdate

router = APIRouter(prefix="/transactions", tags=["Transactions"])


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_transaction(
    txn: TransactionCreate,
    current_user: dict = Depends(get_current_user)
):
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(as_dict=True)

        cursor.execute(
            "SELECT id FROM customers WHERE id = %s AND user_id = %s",
            (txn.customer_id, current_user["user_id"])
        )
        if not cursor.fetchone():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )

        txn_date = txn.txn_date or date.today()

        cursor.execute(
            """
            INSERT INTO transactions (customer_id, type, amount, note, txn_date)
            OUTPUT INSERTED.*
            VALUES (%s, %s, %s, %s, %s)
            """,
            (txn.customer_id, txn.type, txn.amount, txn.note, txn_date)
        )
        new_txn = cursor.fetchone()
        conn.commit()
        return new_txn

    except HTTPException:
        raise
    except Exception as e:
        if conn:
            conn.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create transaction: {str(e)}")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


@router.get("/")
def get_transactions(
    customer_id: Optional[int] = Query(None),
    type: Optional[str] = Query(None),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(as_dict=True)

        query = """
            SELECT 
                t.id, t.customer_id, c.name AS customer_name,
                t.type, t.amount, t.note, t.txn_date, t.created_at
            FROM transactions t
            INNER JOIN customers c ON t.customer_id = c.id
            WHERE c.user_id = %s
        """
        params = [current_user["user_id"]]

        if customer_id is not None:
            query += " AND t.customer_id = %s"
            params.append(customer_id)

        if type is not None:
            query += " AND t.type = %s"
            params.append(type)

        if start_date is not None:
            query += " AND t.txn_date >= %s"
            params.append(start_date)

        if end_date is not None:
            query += " AND t.txn_date <= %s"
            params.append(end_date)

        query += " ORDER BY t.txn_date DESC, t.id DESC"

        cursor.execute(query, tuple(params))
        return cursor.fetchall()

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch transactions: {str(e)}")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


@router.get("/summary")
def get_transactions_summary(
    customer_id: Optional[int] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(as_dict=True)

        query = """
            SELECT
                COALESCE(SUM(CASE WHEN t.type = 'udharo' THEN t.amount ELSE 0 END), 0) AS total_udharo,
                COALESCE(SUM(CASE WHEN t.type = 'payment' THEN t.amount ELSE 0 END), 0) AS total_payment
            FROM transactions t
            INNER JOIN customers c ON t.customer_id = c.id
            WHERE c.user_id = %s
        """
        params = [current_user["user_id"]]

        if customer_id is not None:
            query += " AND t.customer_id = %s"
            params.append(customer_id)

        cursor.execute(query, tuple(params))
        row = cursor.fetchone()

        total_udharo = float(row["total_udharo"])
        total_payment = float(row["total_payment"])
        balance = total_udharo - total_payment

        return {
            "total_udharo": total_udharo,
            "total_payment": total_payment,
            "balance": balance
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to calculate summary: {str(e)}")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


@router.put("/{txn_id}")
def update_transaction(
    txn_id: int,
    txn: TransactionUpdate,
    current_user: dict = Depends(get_current_user)
):
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(as_dict=True)

        cursor.execute(
            """
            SELECT t.id
            FROM transactions t
            INNER JOIN customers c ON t.customer_id = c.id
            WHERE t.id = %s AND c.user_id = %s
            """,
            (txn_id, current_user["user_id"])
        )
        if not cursor.fetchone():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Transaction not found"
            )

        update_data = txn.model_dump(exclude_unset=True)
        if not update_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No fields provided for update"
            )

        if "customer_id" in update_data:
            cursor.execute(
                "SELECT id FROM customers WHERE id = %s AND user_id = %s",
                (update_data["customer_id"], current_user["user_id"])
            )
            if not cursor.fetchone():
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Target customer not found"
                )

        set_clauses = [f"{field} = %s" for field in update_data.keys()]
        params = list(update_data.values())
        params.append(txn_id)

        query = f"""
            UPDATE transactions
            SET {', '.join(set_clauses)}
            OUTPUT INSERTED.*
            WHERE id = %s
        """
        cursor.execute(query, tuple(params))
        updated_txn = cursor.fetchone()
        conn.commit()
        return updated_txn

    except HTTPException:
        raise
    except Exception as e:
        if conn:
            conn.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to update transaction: {str(e)}")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


@router.delete("/{txn_id}")
def delete_transaction(
    txn_id: int,
    current_user: dict = Depends(get_current_user)
):
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(as_dict=True)


        cursor.execute(
            """
            DELETE t
            FROM transactions t
            INNER JOIN customers c ON t.customer_id = c.id
            WHERE t.id = %s AND c.user_id = %s
            """,
            (txn_id, current_user["user_id"])
        )
        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Transaction not found"
            )

        conn.commit()
        return {"message": "Transaction deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        if conn:
            conn.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to delete transaction: {str(e)}")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


