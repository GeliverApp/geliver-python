from __future__ import annotations
from typing import Optional, Union
from pydantic import BaseModel, ConfigDict
from .models import Address


class CreateAddressRequest(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None
    address1: str
    address2: Optional[str] = None
    countryCode: str
    cityName: str
    cityCode: str
    districtName: str
    districtID: Optional[int] = None
    zip: str
    shortName: Optional[str] = None
    isRecipientAddress: Optional[bool] = None


class OrderRequest(BaseModel):
    model_config = ConfigDict(extra="allow", coerce_numbers_to_str=True)

    orderNumber: str
    sourceCode: Optional[str] = None
    sourceIdentifier: Optional[str] = None
    totalAmount: Optional[str] = None
    totalAmountCurrency: Optional[str] = None


class CreateShipmentRequestBase(BaseModel):
    model_config = ConfigDict(coerce_numbers_to_str=True)

    sourceCode: Optional[str] = None
    order: Optional[OrderRequest] = None
    providerAccountID: Optional[str] = None
    productPaymentOnDelivery: Optional[bool] = None
    senderAddressID: Optional[str] = None
    senderAddress: Optional[Address] = None
    length: Optional[str] = None
    width: Optional[str] = None
    height: Optional[str] = None
    distanceUnit: Optional[str] = None
    weight: Optional[str] = None
    massUnit: Optional[str] = None
    providerServiceCode: Optional[str] = None
    test: Optional[bool] = None
    isReturn: Optional[bool] = None


class CreateShipmentWithRecipientID(CreateShipmentRequestBase):
    recipientAddressID: str


class CreateShipmentWithRecipientAddress(CreateShipmentRequestBase):
    recipientAddress: Address


CreateShipmentRequest = Union[CreateShipmentWithRecipientID, CreateShipmentWithRecipientAddress]


class UpdatePackageRequest(BaseModel):
    model_config = ConfigDict(coerce_numbers_to_str=True)

    height: Optional[str] = None
    width: Optional[str] = None
    length: Optional[str] = None
    distanceUnit: Optional[str] = None
    weight: Optional[str] = None
    massUnit: Optional[str] = None


class ReturnShipmentRequest(BaseModel):
    isReturn: Optional[bool] = True
    # Deprecated: use create_return_transaction(...) to create the return and purchase the label immediately.
    willAccept: bool = False
    providerServiceCode: Optional[str] = None
    count: int = 1
    senderAddress: Optional[dict] = None
