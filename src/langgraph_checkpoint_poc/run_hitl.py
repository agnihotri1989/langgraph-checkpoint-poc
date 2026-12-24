import asyncio
import os           
from langgraph.types import Command                                                                             
from dotenv import load_dotenv    
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from psycopg_pool import AsyncConnectionPool
from langgraph_checkpoint_poc.hitl_agent import build_hitl_graph                           

load_dotenv()                                                
DB_URI = os.environ["DATABASE_URL"]   
# yahan dictionry into dictionary hain                        
config = {"configurable": {"thread_id": "refund-501"}}   


async def main() -> None:                                          
    async with AsyncConnectionPool(                                
        DB_URI, open=False, kwargs={"autocommit": True, "prepare_threshold": 0}
    ) as pool:
        checkpointer = AsyncPostgresSaver(pool)                    
        await checkpointer.setup()                                 
        graph = build_hitl_graph(checkpointer=checkpointer)    
        paused = await graph.ainvoke(                                   
            {"request": "Order #501 damaged tha, ₹2500 refund karo."},  
            config=config,                                              
        )    
        print("Paused for approval:", paused["__interrupt__"][0].value)    
        decision = input("Manager decision (approve/reject): ").strip()     
        resumed = await graph.ainvoke(Command(resume=decision), config=config)  
        print("Final Status:", resumed["final_status"])                     


asyncio.run(main())                                                


