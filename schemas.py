from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AppSettings(BaseModel):
    setting_key: str
    setting_value: Optional[str]=None
    description: Optional[str]=None
    updated_at_dt: Optional[Any]=None


class ReadAppSettings(BaseModel):
    setting_key: str
    setting_value: Optional[str]=None
    description: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class AuditLogs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    action_type: Optional[str]=None
    module: Optional[str]=None
    record_id: Optional[Union[int, float]]=None
    before_value: Optional[str]=None
    after_value: Optional[str]=None
    ip_address: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadAuditLogs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    action_type: Optional[str]=None
    module: Optional[str]=None
    record_id: Optional[Union[int, float]]=None
    before_value: Optional[str]=None
    after_value: Optional[str]=None
    ip_address: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Customers(BaseModel):
    name: str
    phone: Optional[str]=None
    email: Optional[str]=None
    address: Optional[str]=None
    city: Optional[str]=None
    loyalty_points: Optional[Union[int, float]]=None
    credit_limit: Optional[float]=None
    outstanding_balance: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCustomers(BaseModel):
    name: str
    phone: Optional[str]=None
    email: Optional[str]=None
    address: Optional[str]=None
    city: Optional[str]=None
    loyalty_points: Optional[Union[int, float]]=None
    credit_limit: Optional[float]=None
    outstanding_balance: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class InventoryBatches(BaseModel):
    medicine_id: Optional[Union[int, float]]=None
    batch_number: str
    expiry_date_dt: Optional[Any]=None
    quantity_received: Optional[Union[int, float]]=None
    quantity_available: Optional[Union[int, float]]=None
    supplier_id: Optional[Union[int, float]]=None
    purchase_price: Optional[float]=None
    received_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadInventoryBatches(BaseModel):
    medicine_id: Optional[Union[int, float]]=None
    batch_number: str
    expiry_date_dt: Optional[Any]=None
    quantity_received: Optional[Union[int, float]]=None
    quantity_available: Optional[Union[int, float]]=None
    supplier_id: Optional[Union[int, float]]=None
    purchase_price: Optional[float]=None
    received_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Medicines(BaseModel):
    name_en: str
    name_ur: Optional[str]=None
    name_ar: Optional[str]=None
    generic_name: Optional[str]=None
    category: Optional[str]=None
    manufacturer: Optional[str]=None
    unit: Optional[str]=None
    barcode: Optional[str]=None
    purchase_price: Optional[float]=None
    sale_price: Optional[float]=None
    tax_class: Optional[str]=None
    reorder_level: Optional[Union[int, float]]=None
    shelf_location: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadMedicines(BaseModel):
    name_en: str
    name_ur: Optional[str]=None
    name_ar: Optional[str]=None
    generic_name: Optional[str]=None
    category: Optional[str]=None
    manufacturer: Optional[str]=None
    unit: Optional[str]=None
    barcode: Optional[str]=None
    purchase_price: Optional[float]=None
    sale_price: Optional[float]=None
    tax_class: Optional[str]=None
    reorder_level: Optional[Union[int, float]]=None
    shelf_location: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Prescriptions(BaseModel):
    customer_id: Optional[Union[int, float]]=None
    doctor_name: Optional[str]=None
    prescription_date_dt: Optional[Any]=None
    dispensed_date_dt: Optional[Any]=None
    status: Optional[str]=None
    notes: Optional[str]=None
    image_path: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadPrescriptions(BaseModel):
    customer_id: Optional[Union[int, float]]=None
    doctor_name: Optional[str]=None
    prescription_date_dt: Optional[Any]=None
    dispensed_date_dt: Optional[Any]=None
    status: Optional[str]=None
    notes: Optional[str]=None
    image_path: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PurchaseItems(BaseModel):
    purchase_id: Optional[Union[int, float]]=None
    medicine_id: Optional[Union[int, float]]=None
    batch_number: Optional[str]=None
    expiry_date_dt: Optional[Any]=None
    quantity: Optional[Union[int, float]]=None
    unit_cost: Optional[float]=None
    line_total: Optional[float]=None
    created_at_dt: Optional[Any]=None


class ReadPurchaseItems(BaseModel):
    purchase_id: Optional[Union[int, float]]=None
    medicine_id: Optional[Union[int, float]]=None
    batch_number: Optional[str]=None
    expiry_date_dt: Optional[Any]=None
    quantity: Optional[Union[int, float]]=None
    unit_cost: Optional[float]=None
    line_total: Optional[float]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Purchases(BaseModel):
    po_number: Optional[str]=None
    supplier_id: Optional[Union[int, float]]=None
    purchase_date_dt: Optional[Any]=None
    grn_date_dt: Optional[Any]=None
    subtotal: Optional[float]=None
    tax_amount: Optional[float]=None
    total_amount: Optional[float]=None
    payment_status: Optional[str]=None
    received_by: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadPurchases(BaseModel):
    po_number: Optional[str]=None
    supplier_id: Optional[Union[int, float]]=None
    purchase_date_dt: Optional[Any]=None
    grn_date_dt: Optional[Any]=None
    subtotal: Optional[float]=None
    tax_amount: Optional[float]=None
    total_amount: Optional[float]=None
    payment_status: Optional[str]=None
    received_by: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SaleItems(BaseModel):
    sale_id: Optional[Union[int, float]]=None
    medicine_id: Optional[Union[int, float]]=None
    batch_id: Optional[Union[int, float]]=None
    quantity: Optional[Union[int, float]]=None
    unit_price: Optional[float]=None
    discount_pct: Optional[float]=None
    tax_pct: Optional[float]=None
    line_total: Optional[float]=None
    created_at_dt: Optional[Any]=None


class ReadSaleItems(BaseModel):
    sale_id: Optional[Union[int, float]]=None
    medicine_id: Optional[Union[int, float]]=None
    batch_id: Optional[Union[int, float]]=None
    quantity: Optional[Union[int, float]]=None
    unit_price: Optional[float]=None
    discount_pct: Optional[float]=None
    tax_pct: Optional[float]=None
    line_total: Optional[float]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Sales(BaseModel):
    customer_id: Optional[Union[int, float]]=None
    cashier_id: Optional[Union[int, float]]=None
    prescription_id: Optional[Union[int, float]]=None
    subtotal: Optional[float]=None
    discount_amount: Optional[float]=None
    tax_amount: Optional[float]=None
    tax_type: Optional[str]=None
    total_amount: Optional[float]=None
    payment_mode: Optional[str]=None
    payment_status: Optional[str]=None
    notes: Optional[str]=None
    sale_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadSales(BaseModel):
    customer_id: Optional[Union[int, float]]=None
    cashier_id: Optional[Union[int, float]]=None
    prescription_id: Optional[Union[int, float]]=None
    subtotal: Optional[float]=None
    discount_amount: Optional[float]=None
    tax_amount: Optional[float]=None
    tax_type: Optional[str]=None
    total_amount: Optional[float]=None
    payment_mode: Optional[str]=None
    payment_status: Optional[str]=None
    notes: Optional[str]=None
    sale_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Suppliers(BaseModel):
    company_name: str
    contact_person: Optional[str]=None
    phone: Optional[str]=None
    email: Optional[str]=None
    address: Optional[str]=None
    city: Optional[str]=None
    country: Optional[str]=None
    payment_terms: Optional[str]=None
    outstanding_balance: Optional[float]=None
    tax_registration_no: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadSuppliers(BaseModel):
    company_name: str
    contact_person: Optional[str]=None
    phone: Optional[str]=None
    email: Optional[str]=None
    address: Optional[str]=None
    city: Optional[str]=None
    country: Optional[str]=None
    payment_terms: Optional[str]=None
    outstanding_balance: Optional[float]=None
    tax_registration_no: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    role: str
    language_preference: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    last_login_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    role: str
    language_preference: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    last_login_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostSales(BaseModel):
    customer_id: Optional[Union[int, float]]=None
    cashier_id: Optional[Union[int, float]]=None
    prescription_id: Optional[Union[int, float]]=None
    subtotal: Optional[Any]=None
    discount_amount: Optional[Any]=None
    tax_amount: Optional[Any]=None
    tax_type: Optional[str]=None
    total_amount: Optional[Any]=None
    payment_mode: Optional[str]=None
    payment_status: Optional[str]=None
    notes: Optional[str]=None
    sale_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPurchaseItems(BaseModel):
    purchase_id: Optional[Union[int, float]]=None
    medicine_id: Optional[Union[int, float]]=None
    batch_number: Optional[str]=None
    expiry_date_dt: Optional[str]=None
    quantity: Optional[Union[int, float]]=None
    unit_cost: Optional[Any]=None
    line_total: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPurchaseItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    purchase_id: Optional[Union[int, float]]=None
    medicine_id: Optional[Union[int, float]]=None
    batch_number: Optional[str]=None
    expiry_date_dt: Optional[str]=None
    quantity: Optional[Union[int, float]]=None
    unit_cost: Optional[Any]=None
    line_total: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAuditLogs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    action_type: Optional[str]=None
    module: Optional[str]=None
    record_id: Optional[Union[int, float]]=None
    before_value: Optional[str]=None
    after_value: Optional[str]=None
    ip_address: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSaleItems(BaseModel):
    sale_id: Optional[Union[int, float]]=None
    medicine_id: Optional[Union[int, float]]=None
    batch_id: Optional[Union[int, float]]=None
    quantity: Optional[Union[int, float]]=None
    unit_price: Optional[Any]=None
    discount_pct: Optional[Any]=None
    tax_pct: Optional[Any]=None
    line_total: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSaleItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    sale_id: Optional[int]=None
    medicine_id: Optional[int]=None
    batch_id: Optional[int]=None
    quantity: Optional[int]=None
    unit_price: Optional[Any]=None
    discount_pct: Optional[Any]=None
    tax_pct: Optional[Any]=None
    line_total: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAuditLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[int]=None
    action_type: Optional[str]=None
    module: Optional[str]=None
    record_id: Optional[int]=None
    before_value: Optional[str]=None
    after_value: Optional[str]=None
    ip_address: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: Optional[int]=None
    full_name: Optional[str]=None
    role: str = Field(..., max_length=50)
    language_preference: Optional[str]=None
    is_active: Optional[int]=None
    last_login_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[int]=None
    full_name: Optional[str]=None
    role: str = Field(..., max_length=50)
    language_preference: Optional[str]=None
    is_active: Optional[int]=None
    last_login_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSalesId(BaseModel):
    id: str = Field(..., max_length=100)
    customer_id: Optional[Union[int, float]]=None
    cashier_id: Optional[Union[int, float]]=None
    prescription_id: Optional[Union[int, float]]=None
    subtotal: Optional[Any]=None
    discount_amount: Optional[Any]=None
    tax_amount: Optional[Any]=None
    tax_type: Optional[str]=None
    total_amount: Optional[Any]=None
    payment_mode: Optional[str]=None
    payment_status: Optional[str]=None
    notes: Optional[str]=None
    sale_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMedicines(BaseModel):
    name_en: str = Field(..., max_length=255)
    name_ur: Optional[str]=None
    name_ar: Optional[str]=None
    generic_name: Optional[str]=None
    category: Optional[str]=None
    manufacturer: Optional[str]=None
    unit: Optional[str]=None
    barcode: Optional[str]=None
    purchase_price: Optional[Any]=None
    sale_price: Optional[Any]=None
    tax_class: Optional[str]=None
    reorder_level: Optional[Union[int, float]]=None
    shelf_location: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMedicinesId(BaseModel):
    id: str = Field(..., max_length=100)
    name_en: str = Field(..., max_length=255)
    name_ur: Optional[str]=None
    name_ar: Optional[str]=None
    generic_name: Optional[str]=None
    category: Optional[str]=None
    manufacturer: Optional[str]=None
    unit: Optional[str]=None
    barcode: Optional[str]=None
    purchase_price: Optional[Any]=None
    sale_price: Optional[Any]=None
    tax_class: Optional[str]=None
    reorder_level: Optional[Union[int, float]]=None
    shelf_location: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSuppliers(BaseModel):
    company_name: str = Field(..., max_length=255)
    contact_person: Optional[str]=None
    phone: Optional[str]=None
    email: Optional[str]=None
    address: Optional[str]=None
    city: Optional[str]=None
    country: Optional[str]=None
    payment_terms: Optional[str]=None
    outstanding_balance: Optional[Any]=None
    tax_registration_no: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostCustomers(BaseModel):
    name: str = Field(..., max_length=100)
    phone: Optional[str]=None
    email: Optional[str]=None
    address: Optional[str]=None
    city: Optional[str]=None
    loyalty_points: Optional[int]=None
    credit_limit: Optional[Any]=None
    outstanding_balance: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCustomersId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    phone: Optional[str]=None
    email: Optional[str]=None
    address: Optional[str]=None
    city: Optional[str]=None
    loyalty_points: Optional[int]=None
    credit_limit: Optional[Any]=None
    outstanding_balance: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostInventoryBatches(BaseModel):
    medicine_id: Optional[Union[int, float]]=None
    batch_number: str = Field(..., max_length=100)
    expiry_date_dt: Optional[str]=None
    quantity_received: Optional[Union[int, float]]=None
    quantity_available: Optional[Union[int, float]]=None
    supplier_id: Optional[Union[int, float]]=None
    purchase_price: Optional[Any]=None
    received_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutInventoryBatchesId(BaseModel):
    id: str = Field(..., max_length=100)
    medicine_id: Optional[Union[int, float]]=None
    batch_number: str = Field(..., max_length=100)
    expiry_date_dt: Optional[str]=None
    quantity_received: Optional[Union[int, float]]=None
    quantity_available: Optional[Union[int, float]]=None
    supplier_id: Optional[Union[int, float]]=None
    purchase_price: Optional[Any]=None
    received_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAppSettings(BaseModel):
    setting_key: str = Field(..., max_length=100)
    setting_value: Optional[str]=None
    description: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAppSettingsId(BaseModel):
    id: str = Field(..., max_length=100)
    setting_key: str = Field(..., max_length=100)
    setting_value: Optional[str]=None
    description: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPurchases(BaseModel):
    po_number: Optional[str]=None
    supplier_id: Optional[Union[int, float]]=None
    purchase_date_dt: Optional[str]=None
    grn_date_dt: Optional[str]=None
    subtotal: Optional[Any]=None
    tax_amount: Optional[Any]=None
    total_amount: Optional[Any]=None
    payment_status: Optional[str]=None
    received_by: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPurchasesId(BaseModel):
    id: str = Field(..., max_length=100)
    po_number: Optional[str]=None
    supplier_id: Optional[Union[int, float]]=None
    purchase_date_dt: Optional[str]=None
    grn_date_dt: Optional[str]=None
    subtotal: Optional[Any]=None
    tax_amount: Optional[Any]=None
    total_amount: Optional[Any]=None
    payment_status: Optional[str]=None
    received_by: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPrescriptions(BaseModel):
    customer_id: Optional[Union[int, float]]=None
    doctor_name: Optional[str]=None
    prescription_date_dt: Optional[str]=None
    dispensed_date_dt: Optional[str]=None
    status: Optional[str]=None
    notes: Optional[str]=None
    image_path: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPrescriptionsId(BaseModel):
    id: str = Field(..., max_length=100)
    customer_id: Optional[Union[int, float]]=None
    doctor_name: Optional[str]=None
    prescription_date_dt: Optional[str]=None
    dispensed_date_dt: Optional[str]=None
    status: Optional[str]=None
    notes: Optional[str]=None
    image_path: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSuppliersId(BaseModel):
    id: str = Field(..., max_length=100)
    company_name: str = Field(..., max_length=255)
    contact_person: Optional[str]=None
    phone: Optional[str]=None
    email: Optional[str]=None
    address: Optional[str]=None
    city: Optional[str]=None
    country: Optional[str]=None
    payment_terms: Optional[str]=None
    outstanding_balance: Optional[Any]=None
    tax_registration_no: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetSalesIdQueryParams(BaseModel):
    """Query parameter validation for get_sales_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPurchaseItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_purchase_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAuditLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_audit_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSaleItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_sale_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePurchaseItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_purchase_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSaleItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_sale_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAuditLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_audit_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSalesIdQueryParams(BaseModel):
    """Query parameter validation for delete_sales_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMedicinesIdQueryParams(BaseModel):
    """Query parameter validation for get_medicines_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMedicinesIdQueryParams(BaseModel):
    """Query parameter validation for delete_medicines_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSuppliersIdQueryParams(BaseModel):
    """Query parameter validation for get_suppliers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCustomersIdQueryParams(BaseModel):
    """Query parameter validation for get_customers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCustomersIdQueryParams(BaseModel):
    """Query parameter validation for delete_customers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetInventoryBatchesIdQueryParams(BaseModel):
    """Query parameter validation for get_inventory_batches_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteInventoryBatchesIdQueryParams(BaseModel):
    """Query parameter validation for delete_inventory_batches_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAppSettingsIdQueryParams(BaseModel):
    """Query parameter validation for get_app_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAppSettingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_app_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPurchasesIdQueryParams(BaseModel):
    """Query parameter validation for get_purchases_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePurchasesIdQueryParams(BaseModel):
    """Query parameter validation for delete_purchases_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPrescriptionsIdQueryParams(BaseModel):
    """Query parameter validation for get_prescriptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePrescriptionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_prescriptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSuppliersIdQueryParams(BaseModel):
    """Query parameter validation for delete_suppliers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
