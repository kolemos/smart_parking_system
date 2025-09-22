from sqlalchemy import Column, Integer, String, Boolean, Enum, DateTime , Numeric
from app.database import Base
import enum

# Enum for slot types
class SlotType(str, enum.Enum):
    COMPACT = "COMPACT"
    REGULAR = "REGULAR"
    LARGE = "LARGE"
    ELECTRIC = "ELECTRIC"

class ParkingSlot(Base):
    __tablename__ = "parking_slots"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    slot_number = Column(String(50), unique=True, nullable=False)
    slot_type = Column(Enum(SlotType), nullable=False, default=SlotType.REGULAR)
    is_occupied = Column(Boolean, default=False)
    occupied_by_license_plate = Column(String(50), nullable=True)
    occupied_at = Column(DateTime, nullable=True)
    reserved_until = Column(DateTime, nullable=True)

class ParkingTicket(Base):
    __tablename__ = "parking_tickets"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    license_plate = Column(String(50), nullable=False, index=True)
    entry_time = Column(DateTime, nullable=True)
    exit_time = Column(DateTime, nullable=True)
    fee_charged = Column(Numeric(10, 2), nullable=True)  
    slot_number = Column(String(20), nullable=True)
