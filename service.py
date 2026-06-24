from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_sales(
    request: Request,
    db: Session,
):

    query = db.query(models.Sales)

    sales_all = query.all()
    sales_all = (
        [new_data.to_dict() for new_data in sales_all] if sales_all else sales_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sales_all": sales_all},
    }
    return res


async def get_sales_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Sales)
    query = query.filter(and_(models.Sales.id == id))

    sales_one = query.first()

    sales_one = (
        (sales_one.to_dict() if hasattr(sales_one, "to_dict") else vars(sales_one))
        if sales_one
        else sales_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sales_one": sales_one},
    }
    return res


async def post_sales(
    request: Request,
    db: Session,
    raw_data: schemas.PostSales,
):
    customer_id: Union[int, float] = raw_data.customer_id
    cashier_id: Union[int, float] = raw_data.cashier_id
    prescription_id: Union[int, float] = raw_data.prescription_id
    subtotal: float = raw_data.subtotal
    discount_amount: float = raw_data.discount_amount
    tax_amount: float = raw_data.tax_amount
    tax_type: str = raw_data.tax_type
    total_amount: float = raw_data.total_amount
    payment_mode: str = raw_data.payment_mode
    payment_status: str = raw_data.payment_status
    notes: str = raw_data.notes
    sale_date_dt: str = convert_to_datetime(raw_data.sale_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "notes": notes,
        "subtotal": subtotal,
        "tax_type": tax_type,
        "cashier_id": cashier_id,
        "tax_amount": tax_amount,
        "customer_id": customer_id,
        "payment_mode": payment_mode,
        "sale_date_dt": sale_date_dt,
        "total_amount": total_amount,
        "created_at_dt": created_at_dt,
        "payment_status": payment_status,
        "discount_amount": discount_amount,
        "prescription_id": prescription_id,
    }
    new_sales = models.Sales(**record_to_be_added)
    db.add(new_sales)
    db.commit()
    db.refresh(new_sales)
    sales_inserted_record = new_sales.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sales_inserted_record": sales_inserted_record},
    }
    return res


async def get_purchase_items(
    request: Request,
    db: Session,
):

    query = db.query(models.PurchaseItems)

    purchase_items_all = query.all()
    purchase_items_all = (
        [new_data.to_dict() for new_data in purchase_items_all]
        if purchase_items_all
        else purchase_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_items_all": purchase_items_all},
    }
    return res


async def get_purchase_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PurchaseItems)
    query = query.filter(and_(models.PurchaseItems.id == id))

    purchase_items_one = query.first()

    purchase_items_one = (
        (
            purchase_items_one.to_dict()
            if hasattr(purchase_items_one, "to_dict")
            else vars(purchase_items_one)
        )
        if purchase_items_one
        else purchase_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_items_one": purchase_items_one},
    }
    return res


async def post_purchase_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostPurchaseItems,
):
    purchase_id: Union[int, float] = raw_data.purchase_id
    medicine_id: Union[int, float] = raw_data.medicine_id
    batch_number: str = raw_data.batch_number
    expiry_date_dt: str = convert_to_datetime(raw_data.expiry_date_dt)
    quantity: Union[int, float] = raw_data.quantity
    unit_cost: float = raw_data.unit_cost
    line_total: float = raw_data.line_total
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "quantity": quantity,
        "unit_cost": unit_cost,
        "line_total": line_total,
        "medicine_id": medicine_id,
        "purchase_id": purchase_id,
        "batch_number": batch_number,
        "created_at_dt": created_at_dt,
        "expiry_date_dt": expiry_date_dt,
    }
    new_purchase_items = models.PurchaseItems(**record_to_be_added)
    db.add(new_purchase_items)
    db.commit()
    db.refresh(new_purchase_items)
    purchase_items_inserted_record = new_purchase_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_items_inserted_record": purchase_items_inserted_record},
    }
    return res


async def put_purchase_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPurchaseItemsId,
):
    id: str = raw_data.id
    purchase_id: Union[int, float] = raw_data.purchase_id
    medicine_id: Union[int, float] = raw_data.medicine_id
    batch_number: str = raw_data.batch_number
    expiry_date_dt: str = convert_to_datetime(raw_data.expiry_date_dt)
    quantity: Union[int, float] = raw_data.quantity
    unit_cost: float = raw_data.unit_cost
    line_total: float = raw_data.line_total
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PurchaseItems)
    query = query.filter(and_(models.PurchaseItems.id == id))
    purchase_items_edited_record = query.first()

    if purchase_items_edited_record:
        for key, value in {
            "id": id,
            "quantity": quantity,
            "unit_cost": unit_cost,
            "line_total": line_total,
            "medicine_id": medicine_id,
            "purchase_id": purchase_id,
            "batch_number": batch_number,
            "created_at_dt": created_at_dt,
            "expiry_date_dt": expiry_date_dt,
        }.items():
            setattr(purchase_items_edited_record, key, value)

        db.commit()

        db.refresh(purchase_items_edited_record)

        purchase_items_edited_record = (
            purchase_items_edited_record.to_dict()
            if hasattr(purchase_items_edited_record, "to_dict")
            else vars(purchase_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_items_edited_record": purchase_items_edited_record},
    }
    return res


async def get_audit_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.AuditLogs)

    audit_logs_all = query.all()
    audit_logs_all = (
        [new_data.to_dict() for new_data in audit_logs_all]
        if audit_logs_all
        else audit_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_all": audit_logs_all},
    }
    return res


async def get_audit_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AuditLogs)
    query = query.filter(and_(models.AuditLogs.id == id))

    audit_logs_one = query.first()

    audit_logs_one = (
        (
            audit_logs_one.to_dict()
            if hasattr(audit_logs_one, "to_dict")
            else vars(audit_logs_one)
        )
        if audit_logs_one
        else audit_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_one": audit_logs_one},
    }
    return res


async def post_audit_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostAuditLogs,
):
    user_id: Union[int, float] = raw_data.user_id
    action_type: str = raw_data.action_type
    module: str = raw_data.module
    record_id: Union[int, float] = raw_data.record_id
    before_value: str = raw_data.before_value
    after_value: str = raw_data.after_value
    ip_address: str = raw_data.ip_address
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "module": module,
        "user_id": user_id,
        "record_id": record_id,
        "ip_address": ip_address,
        "action_type": action_type,
        "after_value": after_value,
        "before_value": before_value,
        "created_at_dt": created_at_dt,
    }
    new_audit_logs = models.AuditLogs(**record_to_be_added)
    db.add(new_audit_logs)
    db.commit()
    db.refresh(new_audit_logs)
    audit_logs_inserted_record = new_audit_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_inserted_record": audit_logs_inserted_record},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """kmeEdCgYTdN3dw0RlCUv2ufKmFDVOKb8fnYUdsCFfEA=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_inventory_batches(
    request: Request,
    db: Session,
):

    query = db.query(models.InventoryBatches)

    inventory_batches_all = query.all()
    inventory_batches_all = (
        [new_data.to_dict() for new_data in inventory_batches_all]
        if inventory_batches_all
        else inventory_batches_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inventory_batches_all": inventory_batches_all},
    }
    return res


async def get_sale_items(
    request: Request,
    db: Session,
):

    query = db.query(models.SaleItems)

    sale_items_all = query.all()
    sale_items_all = (
        [new_data.to_dict() for new_data in sale_items_all]
        if sale_items_all
        else sale_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sale_items_all": sale_items_all},
    }
    return res


async def get_sale_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SaleItems)
    query = query.filter(and_(models.SaleItems.id == id))

    sale_items_one = query.first()

    sale_items_one = (
        (
            sale_items_one.to_dict()
            if hasattr(sale_items_one, "to_dict")
            else vars(sale_items_one)
        )
        if sale_items_one
        else sale_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sale_items_one": sale_items_one},
    }
    return res


async def post_sale_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostSaleItems,
):
    sale_id: Union[int, float] = raw_data.sale_id
    medicine_id: Union[int, float] = raw_data.medicine_id
    batch_id: Union[int, float] = raw_data.batch_id
    quantity: Union[int, float] = raw_data.quantity
    unit_price: float = raw_data.unit_price
    discount_pct: float = raw_data.discount_pct
    tax_pct: float = raw_data.tax_pct
    line_total: float = raw_data.line_total
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "sale_id": sale_id,
        "tax_pct": tax_pct,
        "batch_id": batch_id,
        "quantity": quantity,
        "line_total": line_total,
        "unit_price": unit_price,
        "medicine_id": medicine_id,
        "discount_pct": discount_pct,
        "created_at_dt": created_at_dt,
    }
    new_sale_items = models.SaleItems(**record_to_be_added)
    db.add(new_sale_items)
    db.commit()
    db.refresh(new_sale_items)
    sale_items_inserted_record = new_sale_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sale_items_inserted_record": sale_items_inserted_record},
    }
    return res


async def delete_purchase_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PurchaseItems)
    query = query.filter(and_(models.PurchaseItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        purchase_items_deleted = record_to_delete.to_dict()
    else:
        purchase_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_items_deleted": purchase_items_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """kmeEdCgYTdN3dw0RlCUv2ufKmFDVOKb8fnYUdsCFfEA="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def put_sale_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSaleItemsId,
):
    id: str = raw_data.id
    sale_id: Union[int, float] = raw_data.sale_id
    medicine_id: Union[int, float] = raw_data.medicine_id
    batch_id: Union[int, float] = raw_data.batch_id
    quantity: Union[int, float] = raw_data.quantity
    unit_price: float = raw_data.unit_price
    discount_pct: float = raw_data.discount_pct
    tax_pct: float = raw_data.tax_pct
    line_total: float = raw_data.line_total
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SaleItems)
    query = query.filter(and_(models.SaleItems.id == id))
    sale_items_edited_record = query.first()

    if sale_items_edited_record:
        for key, value in {
            "id": id,
            "sale_id": sale_id,
            "tax_pct": tax_pct,
            "batch_id": batch_id,
            "quantity": quantity,
            "line_total": line_total,
            "unit_price": unit_price,
            "medicine_id": medicine_id,
            "discount_pct": discount_pct,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(sale_items_edited_record, key, value)

        db.commit()

        db.refresh(sale_items_edited_record)

        sale_items_edited_record = (
            sale_items_edited_record.to_dict()
            if hasattr(sale_items_edited_record, "to_dict")
            else vars(sale_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sale_items_edited_record": sale_items_edited_record},
    }
    return res


async def delete_sale_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SaleItems)
    query = query.filter(and_(models.SaleItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sale_items_deleted = record_to_delete.to_dict()
    else:
        sale_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sale_items_deleted": sale_items_deleted},
    }
    return res


async def put_audit_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAuditLogsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    action_type: str = raw_data.action_type
    module: str = raw_data.module
    record_id: Union[int, float] = raw_data.record_id
    before_value: str = raw_data.before_value
    after_value: str = raw_data.after_value
    ip_address: str = raw_data.ip_address
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AuditLogs)
    query = query.filter(and_(models.AuditLogs.id == id))
    audit_logs_edited_record = query.first()

    if audit_logs_edited_record:
        for key, value in {
            "id": id,
            "module": module,
            "user_id": user_id,
            "record_id": record_id,
            "ip_address": ip_address,
            "action_type": action_type,
            "after_value": after_value,
            "before_value": before_value,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(audit_logs_edited_record, key, value)

        db.commit()

        db.refresh(audit_logs_edited_record)

        audit_logs_edited_record = (
            audit_logs_edited_record.to_dict()
            if hasattr(audit_logs_edited_record, "to_dict")
            else vars(audit_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_edited_record": audit_logs_edited_record},
    }
    return res


async def delete_audit_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AuditLogs)
    query = query.filter(and_(models.AuditLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        audit_logs_deleted = record_to_delete.to_dict()
    else:
        audit_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_deleted": audit_logs_deleted},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    role: str = raw_data.role
    language_preference: str = raw_data.language_preference
    is_active: Union[int, float] = raw_data.is_active
    last_login_dt: str = convert_to_datetime(raw_data.last_login_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "role": role,
        "user_id": user_id,
        "full_name": full_name,
        "is_active": is_active,
        "created_at_dt": created_at_dt,
        "last_login_dt": last_login_dt,
        "language_preference": language_preference,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    role: str = raw_data.role
    language_preference: str = raw_data.language_preference
    is_active: Union[int, float] = raw_data.is_active
    last_login_dt: str = convert_to_datetime(raw_data.last_login_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "user_id": user_id,
            "full_name": full_name,
            "is_active": is_active,
            "created_at_dt": created_at_dt,
            "last_login_dt": last_login_dt,
            "language_preference": language_preference,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJyZWFsbWVtb2JpMDQzQGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogIjQ1ZDdiNjNjN2I5NTRiYWNiNjYwYjI5Y2QzNzQ2ZTk3IiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIlNhbG1hblBvc2h0b24iLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODI4ODAyMzAsICJleHBpcnlfdGltZSI6IDE3ODI4ODAyMzB9kDNz4uW2kyu9mcAzLtgxLdjlSun6izhhuG9FYyH3O1sRyHjZPn7Y6gPaj0tQBqCRfRzzezwEKwfuejLfWeBjAQ",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_851192f5774a4d2d90ee3a182481ea91",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def put_sales_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSalesId,
):
    id: str = raw_data.id
    customer_id: Union[int, float] = raw_data.customer_id
    cashier_id: Union[int, float] = raw_data.cashier_id
    prescription_id: Union[int, float] = raw_data.prescription_id
    subtotal: float = raw_data.subtotal
    discount_amount: float = raw_data.discount_amount
    tax_amount: float = raw_data.tax_amount
    tax_type: str = raw_data.tax_type
    total_amount: float = raw_data.total_amount
    payment_mode: str = raw_data.payment_mode
    payment_status: str = raw_data.payment_status
    notes: str = raw_data.notes
    sale_date_dt: str = convert_to_datetime(raw_data.sale_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Sales)
    query = query.filter(and_(models.Sales.id == id))
    sales_edited_record = query.first()

    if sales_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "subtotal": subtotal,
            "tax_type": tax_type,
            "cashier_id": cashier_id,
            "tax_amount": tax_amount,
            "customer_id": customer_id,
            "payment_mode": payment_mode,
            "sale_date_dt": sale_date_dt,
            "total_amount": total_amount,
            "created_at_dt": created_at_dt,
            "payment_status": payment_status,
            "discount_amount": discount_amount,
            "prescription_id": prescription_id,
        }.items():
            setattr(sales_edited_record, key, value)

        db.commit()

        db.refresh(sales_edited_record)

        sales_edited_record = (
            sales_edited_record.to_dict()
            if hasattr(sales_edited_record, "to_dict")
            else vars(sales_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sales_edited_record": sales_edited_record},
    }
    return res


async def delete_sales_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Sales)
    query = query.filter(and_(models.Sales.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sales_deleted = record_to_delete.to_dict()
    else:
        sales_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sales_deleted": sales_deleted},
    }
    return res


async def get_medicines(
    request: Request,
    db: Session,
):

    query = db.query(models.Medicines)

    medicines_all = query.all()
    medicines_all = (
        [new_data.to_dict() for new_data in medicines_all]
        if medicines_all
        else medicines_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"medicines_all": medicines_all},
    }
    return res


async def get_medicines_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Medicines)
    query = query.filter(and_(models.Medicines.id == id))

    medicines_one = query.first()

    medicines_one = (
        (
            medicines_one.to_dict()
            if hasattr(medicines_one, "to_dict")
            else vars(medicines_one)
        )
        if medicines_one
        else medicines_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"medicines_one": medicines_one},
    }
    return res


async def post_medicines(
    request: Request,
    db: Session,
    raw_data: schemas.PostMedicines,
):
    name_en: str = raw_data.name_en
    name_ur: str = raw_data.name_ur
    name_ar: str = raw_data.name_ar
    generic_name: str = raw_data.generic_name
    category: str = raw_data.category
    manufacturer: str = raw_data.manufacturer
    unit: str = raw_data.unit
    barcode: str = raw_data.barcode
    purchase_price: float = raw_data.purchase_price
    sale_price: float = raw_data.sale_price
    tax_class: str = raw_data.tax_class
    reorder_level: Union[int, float] = raw_data.reorder_level
    shelf_location: str = raw_data.shelf_location
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "unit": unit,
        "barcode": barcode,
        "name_ar": name_ar,
        "name_en": name_en,
        "name_ur": name_ur,
        "category": category,
        "is_active": is_active,
        "tax_class": tax_class,
        "sale_price": sale_price,
        "generic_name": generic_name,
        "manufacturer": manufacturer,
        "created_at_dt": created_at_dt,
        "reorder_level": reorder_level,
        "updated_at_dt": updated_at_dt,
        "purchase_price": purchase_price,
        "shelf_location": shelf_location,
    }
    new_medicines = models.Medicines(**record_to_be_added)
    db.add(new_medicines)
    db.commit()
    db.refresh(new_medicines)
    medicines_inserted_record = new_medicines.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"medicines_inserted_record": medicines_inserted_record},
    }
    return res


async def put_medicines_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMedicinesId,
):
    id: str = raw_data.id
    name_en: str = raw_data.name_en
    name_ur: str = raw_data.name_ur
    name_ar: str = raw_data.name_ar
    generic_name: str = raw_data.generic_name
    category: str = raw_data.category
    manufacturer: str = raw_data.manufacturer
    unit: str = raw_data.unit
    barcode: str = raw_data.barcode
    purchase_price: float = raw_data.purchase_price
    sale_price: float = raw_data.sale_price
    tax_class: str = raw_data.tax_class
    reorder_level: Union[int, float] = raw_data.reorder_level
    shelf_location: str = raw_data.shelf_location
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Medicines)
    query = query.filter(and_(models.Medicines.id == id))
    medicines_edited_record = query.first()

    if medicines_edited_record:
        for key, value in {
            "id": id,
            "unit": unit,
            "barcode": barcode,
            "name_ar": name_ar,
            "name_en": name_en,
            "name_ur": name_ur,
            "category": category,
            "is_active": is_active,
            "tax_class": tax_class,
            "sale_price": sale_price,
            "generic_name": generic_name,
            "manufacturer": manufacturer,
            "created_at_dt": created_at_dt,
            "reorder_level": reorder_level,
            "updated_at_dt": updated_at_dt,
            "purchase_price": purchase_price,
            "shelf_location": shelf_location,
        }.items():
            setattr(medicines_edited_record, key, value)

        db.commit()

        db.refresh(medicines_edited_record)

        medicines_edited_record = (
            medicines_edited_record.to_dict()
            if hasattr(medicines_edited_record, "to_dict")
            else vars(medicines_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"medicines_edited_record": medicines_edited_record},
    }
    return res


async def get_customers(
    request: Request,
    db: Session,
):

    query = db.query(models.Customers)

    customers_all = query.all()
    customers_all = (
        [new_data.to_dict() for new_data in customers_all]
        if customers_all
        else customers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_all": customers_all},
    }
    return res


async def delete_medicines_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Medicines)
    query = query.filter(and_(models.Medicines.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        medicines_deleted = record_to_delete.to_dict()
    else:
        medicines_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"medicines_deleted": medicines_deleted},
    }
    return res


async def get_suppliers(
    request: Request,
    db: Session,
):

    query = db.query(models.Suppliers)

    suppliers_all = query.all()
    suppliers_all = (
        [new_data.to_dict() for new_data in suppliers_all]
        if suppliers_all
        else suppliers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"suppliers_all": suppliers_all},
    }
    return res


async def get_suppliers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Suppliers)
    query = query.filter(and_(models.Suppliers.id == id))

    suppliers_one = query.first()

    suppliers_one = (
        (
            suppliers_one.to_dict()
            if hasattr(suppliers_one, "to_dict")
            else vars(suppliers_one)
        )
        if suppliers_one
        else suppliers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"suppliers_one": suppliers_one},
    }
    return res


async def post_suppliers(
    request: Request,
    db: Session,
    raw_data: schemas.PostSuppliers,
):
    company_name: str = raw_data.company_name
    contact_person: str = raw_data.contact_person
    phone: str = raw_data.phone
    email: str = raw_data.email
    address: str = raw_data.address
    city: str = raw_data.city
    country: str = raw_data.country
    payment_terms: str = raw_data.payment_terms
    outstanding_balance: float = raw_data.outstanding_balance
    tax_registration_no: str = raw_data.tax_registration_no
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "city": city,
        "email": email,
        "phone": phone,
        "address": address,
        "country": country,
        "company_name": company_name,
        "created_at_dt": created_at_dt,
        "payment_terms": payment_terms,
        "contact_person": contact_person,
        "outstanding_balance": outstanding_balance,
        "tax_registration_no": tax_registration_no,
    }
    new_suppliers = models.Suppliers(**record_to_be_added)
    db.add(new_suppliers)
    db.commit()
    db.refresh(new_suppliers)
    suppliers_inserted_record = new_suppliers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"suppliers_inserted_record": suppliers_inserted_record},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """kmeEdCgYTdN3dw0RlCUv2ufKmFDVOKb8fnYUdsCFfEA="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_customers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Customers)
    query = query.filter(and_(models.Customers.id == id))

    customers_one = query.first()

    customers_one = (
        (
            customers_one.to_dict()
            if hasattr(customers_one, "to_dict")
            else vars(customers_one)
        )
        if customers_one
        else customers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_one": customers_one},
    }
    return res


async def post_customers(
    request: Request,
    db: Session,
    raw_data: schemas.PostCustomers,
):
    name: str = raw_data.name
    phone: str = raw_data.phone
    email: str = raw_data.email
    address: str = raw_data.address
    city: str = raw_data.city
    loyalty_points: Union[int, float] = raw_data.loyalty_points
    credit_limit: float = raw_data.credit_limit
    outstanding_balance: float = raw_data.outstanding_balance
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "city": city,
        "name": name,
        "email": email,
        "phone": phone,
        "address": address,
        "credit_limit": credit_limit,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "loyalty_points": loyalty_points,
        "outstanding_balance": outstanding_balance,
    }
    new_customers = models.Customers(**record_to_be_added)
    db.add(new_customers)
    db.commit()
    db.refresh(new_customers)
    customers_inserted_record = new_customers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_inserted_record": customers_inserted_record},
    }
    return res


async def put_customers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCustomersId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    phone: str = raw_data.phone
    email: str = raw_data.email
    address: str = raw_data.address
    city: str = raw_data.city
    loyalty_points: Union[int, float] = raw_data.loyalty_points
    credit_limit: float = raw_data.credit_limit
    outstanding_balance: float = raw_data.outstanding_balance
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Customers)
    query = query.filter(and_(models.Customers.id == id))
    customers_edited_record = query.first()

    if customers_edited_record:
        for key, value in {
            "id": id,
            "city": city,
            "name": name,
            "email": email,
            "phone": phone,
            "address": address,
            "credit_limit": credit_limit,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "loyalty_points": loyalty_points,
            "outstanding_balance": outstanding_balance,
        }.items():
            setattr(customers_edited_record, key, value)

        db.commit()

        db.refresh(customers_edited_record)

        customers_edited_record = (
            customers_edited_record.to_dict()
            if hasattr(customers_edited_record, "to_dict")
            else vars(customers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_edited_record": customers_edited_record},
    }
    return res


async def delete_customers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Customers)
    query = query.filter(and_(models.Customers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        customers_deleted = record_to_delete.to_dict()
    else:
        customers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"customers_deleted": customers_deleted},
    }
    return res


async def get_inventory_batches_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.InventoryBatches)
    query = query.filter(and_(models.InventoryBatches.id == id))

    inventory_batches_one = query.first()

    inventory_batches_one = (
        (
            inventory_batches_one.to_dict()
            if hasattr(inventory_batches_one, "to_dict")
            else vars(inventory_batches_one)
        )
        if inventory_batches_one
        else inventory_batches_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inventory_batches_one": inventory_batches_one},
    }
    return res


async def post_inventory_batches(
    request: Request,
    db: Session,
    raw_data: schemas.PostInventoryBatches,
):
    medicine_id: Union[int, float] = raw_data.medicine_id
    batch_number: str = raw_data.batch_number
    expiry_date_dt: str = convert_to_datetime(raw_data.expiry_date_dt)
    quantity_received: Union[int, float] = raw_data.quantity_received
    quantity_available: Union[int, float] = raw_data.quantity_available
    supplier_id: Union[int, float] = raw_data.supplier_id
    purchase_price: float = raw_data.purchase_price
    received_date_dt: str = convert_to_datetime(raw_data.received_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "medicine_id": medicine_id,
        "supplier_id": supplier_id,
        "batch_number": batch_number,
        "created_at_dt": created_at_dt,
        "expiry_date_dt": expiry_date_dt,
        "purchase_price": purchase_price,
        "received_date_dt": received_date_dt,
        "quantity_received": quantity_received,
        "quantity_available": quantity_available,
    }
    new_inventory_batches = models.InventoryBatches(**record_to_be_added)
    db.add(new_inventory_batches)
    db.commit()
    db.refresh(new_inventory_batches)
    inventory_batches_inserted_record = new_inventory_batches.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "inventory_batches_inserted_record": inventory_batches_inserted_record
        },
    }
    return res


async def put_inventory_batches_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutInventoryBatchesId,
):
    id: str = raw_data.id
    medicine_id: Union[int, float] = raw_data.medicine_id
    batch_number: str = raw_data.batch_number
    expiry_date_dt: str = convert_to_datetime(raw_data.expiry_date_dt)
    quantity_received: Union[int, float] = raw_data.quantity_received
    quantity_available: Union[int, float] = raw_data.quantity_available
    supplier_id: Union[int, float] = raw_data.supplier_id
    purchase_price: float = raw_data.purchase_price
    received_date_dt: str = convert_to_datetime(raw_data.received_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.InventoryBatches)
    query = query.filter(and_(models.InventoryBatches.id == id))
    inventory_batches_edited_record = query.first()

    if inventory_batches_edited_record:
        for key, value in {
            "id": id,
            "medicine_id": medicine_id,
            "supplier_id": supplier_id,
            "batch_number": batch_number,
            "created_at_dt": created_at_dt,
            "expiry_date_dt": expiry_date_dt,
            "purchase_price": purchase_price,
            "received_date_dt": received_date_dt,
            "quantity_received": quantity_received,
            "quantity_available": quantity_available,
        }.items():
            setattr(inventory_batches_edited_record, key, value)

        db.commit()

        db.refresh(inventory_batches_edited_record)

        inventory_batches_edited_record = (
            inventory_batches_edited_record.to_dict()
            if hasattr(inventory_batches_edited_record, "to_dict")
            else vars(inventory_batches_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inventory_batches_edited_record": inventory_batches_edited_record},
    }
    return res


async def delete_inventory_batches_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.InventoryBatches)
    query = query.filter(and_(models.InventoryBatches.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        inventory_batches_deleted = record_to_delete.to_dict()
    else:
        inventory_batches_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inventory_batches_deleted": inventory_batches_deleted},
    }
    return res


async def get_app_settings(
    request: Request,
    db: Session,
):

    query = db.query(models.AppSettings)

    app_settings_all = query.all()
    app_settings_all = (
        [new_data.to_dict() for new_data in app_settings_all]
        if app_settings_all
        else app_settings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_settings_all": app_settings_all},
    }
    return res


async def get_app_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AppSettings)
    query = query.filter(and_(models.AppSettings.id == id))

    app_settings_one = query.first()

    app_settings_one = (
        (
            app_settings_one.to_dict()
            if hasattr(app_settings_one, "to_dict")
            else vars(app_settings_one)
        )
        if app_settings_one
        else app_settings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_settings_one": app_settings_one},
    }
    return res


async def post_app_settings(
    request: Request,
    db: Session,
    raw_data: schemas.PostAppSettings,
):
    setting_key: str = raw_data.setting_key
    setting_value: str = raw_data.setting_value
    description: str = raw_data.description
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "description": description,
        "setting_key": setting_key,
        "setting_value": setting_value,
        "updated_at_dt": updated_at_dt,
    }
    new_app_settings = models.AppSettings(**record_to_be_added)
    db.add(new_app_settings)
    db.commit()
    db.refresh(new_app_settings)
    app_settings_inserted_record = new_app_settings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_settings_inserted_record": app_settings_inserted_record},
    }
    return res


async def put_app_settings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAppSettingsId,
):
    id: str = raw_data.id
    setting_key: str = raw_data.setting_key
    setting_value: str = raw_data.setting_value
    description: str = raw_data.description
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.AppSettings)
    query = query.filter(and_(models.AppSettings.id == id))
    app_settings_edited_record = query.first()

    if app_settings_edited_record:
        for key, value in {
            "id": id,
            "description": description,
            "setting_key": setting_key,
            "setting_value": setting_value,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(app_settings_edited_record, key, value)

        db.commit()

        db.refresh(app_settings_edited_record)

        app_settings_edited_record = (
            app_settings_edited_record.to_dict()
            if hasattr(app_settings_edited_record, "to_dict")
            else vars(app_settings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_settings_edited_record": app_settings_edited_record},
    }
    return res


async def delete_app_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AppSettings)
    query = query.filter(and_(models.AppSettings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        app_settings_deleted = record_to_delete.to_dict()
    else:
        app_settings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_settings_deleted": app_settings_deleted},
    }
    return res


async def get_purchases(
    request: Request,
    db: Session,
):

    query = db.query(models.Purchases)

    purchases_all = query.all()
    purchases_all = (
        [new_data.to_dict() for new_data in purchases_all]
        if purchases_all
        else purchases_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchases_all": purchases_all},
    }
    return res


async def get_purchases_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Purchases)
    query = query.filter(and_(models.Purchases.id == id))

    purchases_one = query.first()

    purchases_one = (
        (
            purchases_one.to_dict()
            if hasattr(purchases_one, "to_dict")
            else vars(purchases_one)
        )
        if purchases_one
        else purchases_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchases_one": purchases_one},
    }
    return res


async def post_purchases(
    request: Request,
    db: Session,
    raw_data: schemas.PostPurchases,
):
    po_number: str = raw_data.po_number
    supplier_id: Union[int, float] = raw_data.supplier_id
    purchase_date_dt: str = convert_to_datetime(raw_data.purchase_date_dt)
    grn_date_dt: str = convert_to_datetime(raw_data.grn_date_dt)
    subtotal: float = raw_data.subtotal
    tax_amount: float = raw_data.tax_amount
    total_amount: float = raw_data.total_amount
    payment_status: str = raw_data.payment_status
    received_by: Union[int, float] = raw_data.received_by
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "notes": notes,
        "subtotal": subtotal,
        "po_number": po_number,
        "tax_amount": tax_amount,
        "grn_date_dt": grn_date_dt,
        "received_by": received_by,
        "supplier_id": supplier_id,
        "total_amount": total_amount,
        "created_at_dt": created_at_dt,
        "payment_status": payment_status,
        "purchase_date_dt": purchase_date_dt,
    }
    new_purchases = models.Purchases(**record_to_be_added)
    db.add(new_purchases)
    db.commit()
    db.refresh(new_purchases)
    purchases_inserted_record = new_purchases.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchases_inserted_record": purchases_inserted_record},
    }
    return res


async def put_purchases_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPurchasesId,
):
    id: str = raw_data.id
    po_number: str = raw_data.po_number
    supplier_id: Union[int, float] = raw_data.supplier_id
    purchase_date_dt: str = convert_to_datetime(raw_data.purchase_date_dt)
    grn_date_dt: str = convert_to_datetime(raw_data.grn_date_dt)
    subtotal: float = raw_data.subtotal
    tax_amount: float = raw_data.tax_amount
    total_amount: float = raw_data.total_amount
    payment_status: str = raw_data.payment_status
    received_by: Union[int, float] = raw_data.received_by
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Purchases)
    query = query.filter(and_(models.Purchases.id == id))
    purchases_edited_record = query.first()

    if purchases_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "subtotal": subtotal,
            "po_number": po_number,
            "tax_amount": tax_amount,
            "grn_date_dt": grn_date_dt,
            "received_by": received_by,
            "supplier_id": supplier_id,
            "total_amount": total_amount,
            "created_at_dt": created_at_dt,
            "payment_status": payment_status,
            "purchase_date_dt": purchase_date_dt,
        }.items():
            setattr(purchases_edited_record, key, value)

        db.commit()

        db.refresh(purchases_edited_record)

        purchases_edited_record = (
            purchases_edited_record.to_dict()
            if hasattr(purchases_edited_record, "to_dict")
            else vars(purchases_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchases_edited_record": purchases_edited_record},
    }
    return res


async def delete_purchases_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Purchases)
    query = query.filter(and_(models.Purchases.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        purchases_deleted = record_to_delete.to_dict()
    else:
        purchases_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchases_deleted": purchases_deleted},
    }
    return res


async def get_prescriptions(
    request: Request,
    db: Session,
):

    query = db.query(models.Prescriptions)

    prescriptions_all = query.all()
    prescriptions_all = (
        [new_data.to_dict() for new_data in prescriptions_all]
        if prescriptions_all
        else prescriptions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prescriptions_all": prescriptions_all},
    }
    return res


async def get_prescriptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Prescriptions)
    query = query.filter(and_(models.Prescriptions.id == id))

    prescriptions_one = query.first()

    prescriptions_one = (
        (
            prescriptions_one.to_dict()
            if hasattr(prescriptions_one, "to_dict")
            else vars(prescriptions_one)
        )
        if prescriptions_one
        else prescriptions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prescriptions_one": prescriptions_one},
    }
    return res


async def post_prescriptions(
    request: Request,
    db: Session,
    raw_data: schemas.PostPrescriptions,
):
    customer_id: Union[int, float] = raw_data.customer_id
    doctor_name: str = raw_data.doctor_name
    prescription_date_dt: str = convert_to_datetime(raw_data.prescription_date_dt)
    dispensed_date_dt: str = convert_to_datetime(raw_data.dispensed_date_dt)
    status: str = raw_data.status
    notes: str = raw_data.notes
    image_path: str = raw_data.image_path
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "notes": notes,
        "status": status,
        "image_path": image_path,
        "customer_id": customer_id,
        "doctor_name": doctor_name,
        "created_at_dt": created_at_dt,
        "dispensed_date_dt": dispensed_date_dt,
        "prescription_date_dt": prescription_date_dt,
    }
    new_prescriptions = models.Prescriptions(**record_to_be_added)
    db.add(new_prescriptions)
    db.commit()
    db.refresh(new_prescriptions)
    prescriptions_inserted_record = new_prescriptions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prescriptions_inserted_record": prescriptions_inserted_record},
    }
    return res


async def put_prescriptions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPrescriptionsId,
):
    id: str = raw_data.id
    customer_id: Union[int, float] = raw_data.customer_id
    doctor_name: str = raw_data.doctor_name
    prescription_date_dt: str = convert_to_datetime(raw_data.prescription_date_dt)
    dispensed_date_dt: str = convert_to_datetime(raw_data.dispensed_date_dt)
    status: str = raw_data.status
    notes: str = raw_data.notes
    image_path: str = raw_data.image_path
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Prescriptions)
    query = query.filter(and_(models.Prescriptions.id == id))
    prescriptions_edited_record = query.first()

    if prescriptions_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "status": status,
            "image_path": image_path,
            "customer_id": customer_id,
            "doctor_name": doctor_name,
            "created_at_dt": created_at_dt,
            "dispensed_date_dt": dispensed_date_dt,
            "prescription_date_dt": prescription_date_dt,
        }.items():
            setattr(prescriptions_edited_record, key, value)

        db.commit()

        db.refresh(prescriptions_edited_record)

        prescriptions_edited_record = (
            prescriptions_edited_record.to_dict()
            if hasattr(prescriptions_edited_record, "to_dict")
            else vars(prescriptions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prescriptions_edited_record": prescriptions_edited_record},
    }
    return res


async def delete_prescriptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Prescriptions)
    query = query.filter(and_(models.Prescriptions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        prescriptions_deleted = record_to_delete.to_dict()
    else:
        prescriptions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prescriptions_deleted": prescriptions_deleted},
    }
    return res


async def put_suppliers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSuppliersId,
):
    id: str = raw_data.id
    company_name: str = raw_data.company_name
    contact_person: str = raw_data.contact_person
    phone: str = raw_data.phone
    email: str = raw_data.email
    address: str = raw_data.address
    city: str = raw_data.city
    country: str = raw_data.country
    payment_terms: str = raw_data.payment_terms
    outstanding_balance: float = raw_data.outstanding_balance
    tax_registration_no: str = raw_data.tax_registration_no
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Suppliers)
    query = query.filter(and_(models.Suppliers.id == id))
    suppliers_edited_record = query.first()

    if suppliers_edited_record:
        for key, value in {
            "id": id,
            "city": city,
            "email": email,
            "phone": phone,
            "address": address,
            "country": country,
            "company_name": company_name,
            "created_at_dt": created_at_dt,
            "payment_terms": payment_terms,
            "contact_person": contact_person,
            "outstanding_balance": outstanding_balance,
            "tax_registration_no": tax_registration_no,
        }.items():
            setattr(suppliers_edited_record, key, value)

        db.commit()

        db.refresh(suppliers_edited_record)

        suppliers_edited_record = (
            suppliers_edited_record.to_dict()
            if hasattr(suppliers_edited_record, "to_dict")
            else vars(suppliers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"suppliers_edited_record": suppliers_edited_record},
    }
    return res


async def delete_suppliers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Suppliers)
    query = query.filter(and_(models.Suppliers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        suppliers_deleted = record_to_delete.to_dict()
    else:
        suppliers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"suppliers_deleted": suppliers_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
