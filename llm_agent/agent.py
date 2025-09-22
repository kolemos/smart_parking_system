from google import adk
# from google.generativeai import configure, GenerativeModel
import httpx
from typing import Dict
from dotenv import load_dotenv
load_dotenv()

# # Configure LLM
# # configure(api_key="YOUR_GOOGLE_API_KEY")
# GEMINI_2_FLASH = "gemini-2.0-flash"
# llm = GenerativeModel(GEMINI_2_FLASH)

# Tool 1: Get available slots
def get_available_slots():
    response = httpx.get("http://localhost:8001/api/parking/available")
    return response.json()

# Tool 2: Get vehicle history
def get_vehicle_history(license_plate: str):
    response = httpx.get(f"http://localhost:8001/api/parking/history/{license_plate}")
    return response.json()

# Tool 3: Reserve a slot
def reserve_slot(slot_id: int, minutes: int, license_plate: str):
    try:
        response = httpx.post(
            "http://localhost:8001/api/parking/reserve",
            json={
                "slot_id": slot_id,
                "minutes": minutes,
                "license_plate": license_plate
            },
            timeout=10.0
        )
        response.raise_for_status()  # raises HTTPStatusError for 4xx/5xx
        return response.json()
    except httpx.HTTPStatusError as e:
        print(f"HTTP error: {e.response.status_code} - {e.response.text}")
    except httpx.RequestError as e:
        print(f"sRequest failed: {str(e)}")


# Tool 4: cancel a slot
def cancel_reservation(slot_number: str) -> Dict:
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

# Define agent
root_agent = adk.Agent(
    name="SmartParkingAgent",
    description=(
        "Agent to answer questions about Smart Parking System ."
    ),
    instruction=(
                 """
                You are an assistant for a smart parking system. 
                 You can check available slots, make reservations, and fetch vehicle history.
                 """
                 ),
    tools=[get_available_slots, get_vehicle_history, reserve_slot, cancel_reservation],
    model="gemini-2.0-flash",
)

# async def run_agent():
#     async for event in agent.run_async(
#         user_id="user123",
#         session_id="session123",
#         new_message="Reserve slot 3 for 30 minutes for car ABC123"
#     ):
#      print("Event:", event)