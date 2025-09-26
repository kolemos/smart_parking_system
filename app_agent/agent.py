
import asyncio
import os
import sys
# from google import adk
from google.adk import Agent
from google.adk.runners import InMemoryRunner
from google.adk.sessions import Session
from google.genai import types
from app_agent.tool import get_available_slots

from dotenv import load_dotenv
load_dotenv()

GEMINI_2_FLASH = "gemini-2.0-flash"
app_name = 'smart_parking_system'
user_dict = {}

root_agent = Agent(
        model=GEMINI_2_FLASH,
        name="parking_agent",
        description=(
           "Agent to answer questions about Smart Parking System ."
        ),
        instruction=(
            """
                You are an assistant for a smart parking system. 
                You can check available slots, make reservations, and fetch vehicle history.
            """
        ),
        tools=[get_available_slots],
)


runner = InMemoryRunner(
        agent=root_agent,
        app_name=app_name,
    )

async def get_session_id(userid):
    if userid in user_dict:
       return user_dict[userid] 
   
    user_session = await runner.session_service.create_session(
        app_name=app_name, user_id=userid
    )
    user_dict[userid]=user_session.id
    return user_session.id

async def run_prompt(sessionid, new_message: str , userid):
        results=[]
        content = types.Content(
                role='user', parts=[types.Part.from_text(text=new_message)]
            )
        print(f'** User({userid}) says:', content.model_dump(exclude_none=True))
        async for event in runner.run_async(
            user_id=userid,
            session_id=sessionid,
            new_message=content,
        ):
            if event.content.parts and event.content.parts[0].text:
                resp=f'** {event.author}: {event.content.parts[0].text}'
                print(event.content)
                results.append(resp)
        return results

async def run_agent(query,user_id):
     
    print(f'======================{query}')
    # 2. Set or load other variables
    # user_id= 'user1'

    # 3. Define Your Agent
    root_agent = Agent(
        model=GEMINI_2_FLASH,
        name="parking_agent",
        description=(
           "Agent to answer questions about Smart Parking System ."
        ),
        instruction=(
            """
                You are an assistant for a smart parking system. 
                You can check available slots, make reservations, and fetch vehicle history.
            """
        )
        # before_model_callback=log_query_to_model,
        # after_model_callback=log_model_response,
        # # when we use output schema needs to deisable folowing , shema CountryCapital
        # disallow_transfer_to_parent=True,
        # disallow_transfer_to_peers=True,
        # output_schema=CountryCapital,
    )

    # 3. Create a Runner
    runner = InMemoryRunner(
        agent=root_agent,
        app_name=app_name,
    )

    # 4. Create a session
    my_session = await runner.session_service.create_session(
        app_name=app_name, user_id=user_id
    )

    # 5. Prepare a function to package a user's message as
    # genai.types.Content, run it asynchronously, and iterate
    # through the response 
    results = []
    async def run_prompt(session: Session, new_message: str):
        content = types.Content(
                role='user', parts=[types.Part.from_text(text=new_message)]
            )
        print('** User says:', content.model_dump(exclude_none=True))
        async for event in runner.run_async(
            user_id=user_id,
            session_id=session.id,
            new_message=content,
        ):
            if event.content.parts and event.content.parts[0].text:
                resp=f'** {event.author}: {event.content.parts[0].text}'
                print(resp)
                results.append(resp)



    # 6. Use this function on a new query
    await run_prompt(my_session, query)
    return results 

# if __name__ == "__main__":
#     query = "What is the capital of France?"
#     userid = 'user1'
#     asyncio.run(run_agent(query, userid))


