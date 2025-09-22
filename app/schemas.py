# from models import SlotType
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from decimal import Decimal
class ParkingSlotBase(BaseModel):
    slot_number: str
    slot_type: str


class ParkingSlotResponse(ParkingSlotBase):
    id: int
    is_occupied: bool
    reserved_until: Optional[datetime]

    class Config:
        from_attributes = True

class ParkingTicketBase(BaseModel):
    license_plate: str
    slot_number: Optional[str]

class ParkingTicketResponse(ParkingTicketBase):
    id: int
    entry_time: Optional[datetime]
    exit_time: Optional[datetime]
    fee_charged: Optional[Decimal]

    class Config:
        from_attributes = True


class ParkingSlotUpdate(BaseModel):
    is_occupied: Optional[bool] = None
    occupied_by_license_plate: Optional[str] = None
    occupied_at: Optional[datetime] = None
    reserved_until: Optional[datetime] = None
