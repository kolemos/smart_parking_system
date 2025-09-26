
from dotenv import load_dotenv
from app.database import get_db
from app.models import ParkingSlot
from sqlalchemy.future import select
from sqlalchemy.inspection import inspect
# from typing import List
# from app.schemas import ParkingSlotResponse, ParkingTicketResponse, ParkingSlotUpdate
load_dotenv()


# Tool 1: Get available slots
def model_to_dict(obj):
    """
    Convert a SQLAlchemy ORM object to dict containing only column attributes.
    """
    return {c.key: getattr(obj, c.key) for c in inspect(obj).mapper.column_attrs}

async def get_available_slots():
    async for db in get_db():
        result = await db.execute(
            select(ParkingSlot).where(ParkingSlot.is_occupied == False)
        )
        slots = result.scalars().all()
        # Convert ORM to dict
        return [model_to_dict(s) for s in slots]
        return [
            {"slot_number": s.slot_number, "is_occupied": s.is_occupied}
            for s in slots
        ]

# # Tool 2: Get vehicle history
# def get_vehicle_history(license_plate: str):
#     response =  httpx.get(f"http://localhost:8001/api/parking/history/{license_plate}")
#     return response.json()

# # Tool 3: Reserve a slot
# def reserve_slot(slot_id: int, minutes: int, license_plate: str):
#     try:
#         response = httpx.post(
#             "http://localhost:8001/api/parking/reserve",
#             json={
#                 "slot_id": slot_id,
#                 "minutes": minutes,
#                 "license_plate": license_plate
#             },
#             timeout=10.0
#         )
#         response.raise_for_status()  # raises HTTPStatusError for 4xx/5xx
#         return response.json()
#     except httpx.HTTPStatusError as e:
#         print(f"HTTP error: {e.response.status_code} - {e.response.text}")
#     except httpx.RequestError as e:
#         print(f"sRequest failed: {str(e)}")


# # Tool 4: cancel a slot
# def cancel_reservation(slot_number: str) -> Dict:
    """
    Cancel an existing parking reservation by slot number.
    """
    try:
        response = httpx.delete(
            f"http://localhost:8001/api/parking/reserve/{slot_number}",
            timeout=10.0
        )
        response.raise_for_status()
        return response.json()
    except httpx.HTTPStatusError as e:
        return {"error": f"HTTP {e.response.status_code} - {e.response.text}"}
    except httpx.RequestError as e:
        return {"error": f"Request failed: {str(e)}"}