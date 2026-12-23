import asyncio
import os    
import sys                                                                      
from dotenv import load_dotenv   
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from psycopg_pool import AsyncConnectionPool  
from langgraph_checkpoint_poc.agent import build_graph

load_dotenv()                                                                      
DB_URI = os.environ["DATABASE_URL"]  
config = {"configurable": {"thread_id": "cloud-customer-101"}}
user_msg = sys.argv[1] if len(sys.argv) > 1 else "Mera naam kya hai?"   

async def main() -> None:                                                         
    async with AsyncConnectionPool(                                               
        DB_URI, open=False, kwargs={"autocommit": True, "prepare_threshold": 0}
    ) as pool:
        checkpointer = AsyncPostgresSaver(pool)
        await checkpointer.setup()
        graph = build_graph(checkpointer=checkpointer)
        result = await graph.ainvoke({"messages": [f"User: {user_msg}"]}, config=config)
        print("Cloud Reply:", result["messages"][-1])


asyncio.run(main())