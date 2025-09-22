from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.database import get_db
from app.models import ParkingSlot, ParkingTicket
from app.schemas import ParkingSlotResponse, ParkingTicketResponse, ParkingSlotUpdate
from datetime import datetime, timedelta

router = APIRouter(prefix="/api/parking", tags=["Parking"])

# 1️ Vehicle Entry
@router.post("/entry", response_model=ParkingTicketResponse)
async def vehicle_entry(license_plate: str, slot_number: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ParkingSlot).where(ParkingSlot.slot_number == slot_number, ParkingSlot.is_occupied == False))
    slot = result.scalar_one_or_none()
    if not slot:
        raise HTTPException(status_code=409, detail="slot not available/found")

    # Mark slot occupied
    slot.is_occupied = True
    slot.occupied_by_license_plate = license_plate
    slot.occupied_at = datetime.utcnow()

    ticket = ParkingTicket(
        license_plate=license_plate,
        entry_time=datetime.utcnow(),
        slot_number=slot.slot_number,
        # fee_charged=20  # will update code later to be dynamic
    )
    db.add(ticket)
    await db.commit()
    await db.refresh(ticket)
    return ticket


# 2️ Vehicle Exit & Fee Calculation
@router.post("/exit/{ticket_id}", response_model=ParkingTicketResponse)
async def vehicle_exit(ticket_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ParkingTicket).where(ParkingTicket.id == ticket_id))
    ticket = result.scalar_one_or_none()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    ticket.exit_time = datetime.utcnow()
    duration_hours = (ticket.exit_time - ticket.entry_time).total_seconds() / 3600
    ticket.fee_charged = round(duration_hours * 20, 2)  # ₹20/hr example pricing

    # Free the slot
    slot_result = await db.execute(select(ParkingSlot).where(ParkingSlot.slot_number == ticket.slot_number))
    slot = slot_result.scalar_one_or_none()
    if slot:
        slot.is_occupied = False
        slot.occupied_by_license_plate = None
        slot.occupied_at = None
        # slot.reserved_until = None

    await db.commit()
    await db.refresh(ticket)
    return ticket


# 3️ Get Available Parking Slots
@router.get("/available", response_model=list[ParkingSlotResponse])
async def available_slots(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ParkingSlot).where(ParkingSlot.is_occupied == False))
    return result.scalars().all()


# 4️ Reserve a Parking Slot
@router.post("/reserve", response_model=ParkingSlotResponse)
async def reserve_slot(slot_id: int, minutes: int, license_plate : str, db: AsyncSession = Depends(get_db)):
    print(f'{slot_id},{minutes},{license_plate}')
    result = await db.execute(select(ParkingSlot).where(ParkingSlot.id == slot_id, ParkingSlot.is_occupied == False))
    slot = result.scalar_one_or_none()
    if not slot:
        raise HTTPException(status_code=409, detail="Slot not available")

    slot.reserved_until = datetime.utcnow() + timedelta(minutes=minutes)
    slot.occupied_by_license_plate = license_plate
    await db.commit()
    await db.refresh(slot)
    return slot


# 5 Cancel Reservation
@router.delete("/reserve/{slot_number}", response_model=ParkingSlotResponse)
async def cancel_reservation(slot_number, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ParkingSlot).where(ParkingSlot.slot_number == slot_number))
    slot = result.scalar_one_or_none()
    if not slot:
        raise HTTPException(status_code=404, detail="Reservation not found")

    slot.reserved_until = None
    await db.commit()
    await db.refresh(slot)
    return slot


# 6️ Search Vehicles by License Plate
@router.get("/search", response_model=list[ParkingTicketResponse])
async def search_vehicle(query: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ParkingTicket).where(ParkingTicket.license_plate.like(f"%{query}%")))
    return result.scalars().all()


# 7️ Get Parking History for a Vehicle
@router.get("/history/{license_plate}", response_model=list[ParkingTicketResponse])
async def vehicle_history(license_plate: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ParkingTicket).where(ParkingTicket.license_plate == license_plate))
    return result.scalars().all()
