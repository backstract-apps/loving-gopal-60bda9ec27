from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AppSettings(Base):
    __tablename__ = "app_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    setting_key = Column(String)
    setting_value = Column(String, nullable=True)
    description = Column(String, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class AuditLogs(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    action_type = Column(String, nullable=True)
    module = Column(String, nullable=True)
    record_id = Column(Integer, nullable=True)
    before_value = Column(String, nullable=True)
    after_value = Column(String, nullable=True)
    ip_address = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Customers(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    phone = Column(String, nullable=True)
    email = Column(String, nullable=True)
    address = Column(String, nullable=True)
    city = Column(String, nullable=True)
    loyalty_points = Column(Integer, nullable=True)
    credit_limit = Column(Float, nullable=True)
    outstanding_balance = Column(Float, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class InventoryBatches(Base):
    __tablename__ = "inventory_batches"

    id = Column(Integer, primary_key=True, autoincrement=True)
    medicine_id = Column(Integer, nullable=True)
    batch_number = Column(String)
    expiry_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    quantity_received = Column(Integer, nullable=True)
    quantity_available = Column(Integer, nullable=True)
    supplier_id = Column(Integer, nullable=True)
    purchase_price = Column(Float, nullable=True)
    received_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Medicines(Base):
    __tablename__ = "medicines"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name_en = Column(String)
    name_ur = Column(String, nullable=True)
    name_ar = Column(String, nullable=True)
    generic_name = Column(String, nullable=True)
    category = Column(String, nullable=True)
    manufacturer = Column(String, nullable=True)
    unit = Column(String, nullable=True)
    barcode = Column(String, nullable=True)
    purchase_price = Column(Float, nullable=True)
    sale_price = Column(Float, nullable=True)
    tax_class = Column(String, nullable=True)
    reorder_level = Column(Integer, nullable=True)
    shelf_location = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Prescriptions(Base):
    __tablename__ = "prescriptions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    customer_id = Column(Integer, nullable=True)
    doctor_name = Column(String, nullable=True)
    prescription_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    dispensed_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    status = Column(String, nullable=True)
    notes = Column(String, nullable=True)
    image_path = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PurchaseItems(Base):
    __tablename__ = "purchase_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    purchase_id = Column(Integer, nullable=True)
    medicine_id = Column(Integer, nullable=True)
    batch_number = Column(String, nullable=True)
    expiry_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    quantity = Column(Integer, nullable=True)
    unit_cost = Column(Float, nullable=True)
    line_total = Column(Float, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Purchases(Base):
    __tablename__ = "purchases"

    id = Column(Integer, primary_key=True, autoincrement=True)
    po_number = Column(String, nullable=True)
    supplier_id = Column(Integer, nullable=True)
    purchase_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    grn_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    subtotal = Column(Float, nullable=True)
    tax_amount = Column(Float, nullable=True)
    total_amount = Column(Float, nullable=True)
    payment_status = Column(String, nullable=True)
    received_by = Column(Integer, nullable=True)
    notes = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SaleItems(Base):
    __tablename__ = "sale_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    sale_id = Column(Integer, nullable=True)
    medicine_id = Column(Integer, nullable=True)
    batch_id = Column(Integer, nullable=True)
    quantity = Column(Integer, nullable=True)
    unit_price = Column(Float, nullable=True)
    discount_pct = Column(Float, nullable=True)
    tax_pct = Column(Float, nullable=True)
    line_total = Column(Float, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Sales(Base):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, autoincrement=True)
    customer_id = Column(Integer, nullable=True)
    cashier_id = Column(Integer, nullable=True)
    prescription_id = Column(Integer, nullable=True)
    subtotal = Column(Float, nullable=True)
    discount_amount = Column(Float, nullable=True)
    tax_amount = Column(Float, nullable=True)
    tax_type = Column(String, nullable=True)
    total_amount = Column(Float, nullable=True)
    payment_mode = Column(String, nullable=True)
    payment_status = Column(String, nullable=True)
    notes = Column(String, nullable=True)
    sale_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Suppliers(Base):
    __tablename__ = "suppliers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    company_name = Column(String)
    contact_person = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    email = Column(String, nullable=True)
    address = Column(String, nullable=True)
    city = Column(String, nullable=True)
    country = Column(String, nullable=True)
    payment_terms = Column(String, nullable=True)
    outstanding_balance = Column(Float, nullable=True)
    tax_registration_no = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserProfiles(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    full_name = Column(String, nullable=True)
    role = Column(String)
    language_preference = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)
    last_login_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


