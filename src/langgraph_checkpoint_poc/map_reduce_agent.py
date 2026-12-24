from operator import add                                
from typing import Annotated, TypedDict  
from langgraph.graph import END, START, StateGraph               
from langgraph.types import Send
from langgraph_checkpoint_poc.agent import MODEL_ID, client                                                                     

class MapReduceState(TypedDict, total=False):           
    topics: list[str]                                   
    reports: Annotated[list[str], add]                  
    final_brief: str                                    


class WorkerState(TypedDict):                           
    topic: str                                          

def fan_out_workers(state: MapReduceState) -> list[Send]:             
    return [Send("worker", {"topic": t}) for t in state["topics"]]    

async def research_worker_node(state: WorkerState) -> dict:                                            
    topic = state["topic"]                                                                             
    prompt = f"Give 1 short sentence on why {topic} is great for opening a tech startup office."       
    resp = await client.aio.models.generate_content(model=MODEL_ID, contents=prompt)                   
    return {"reports": [f"{topic}: {(resp.text or '').strip()}"]}

async def reduce_summary_node(state: MapReduceState) -> dict:                              
    joined = "\n".join(state.get("reports", []))                                           
    prompt = f"Combine these city reports into a crisp 2-line recommendation:\n{joined}"   
    resp = await client.aio.models.generate_content(model=MODEL_ID, contents=prompt)       
    return {"final_brief": (resp.text or "").strip()}

def build_map_reduce_graph(checkpointer=None):                         
    builder = StateGraph(MapReduceState)                               
    builder.add_node("worker", research_worker_node)                   
    builder.add_node("reducer", reduce_summary_node)                   
    builder.add_conditional_edges(START, fan_out_workers, ["worker"])  
    builder.add_edge("worker", "reducer")                              
    builder.add_edge("reducer", END)                                   
    return builder.compile(checkpointer=checkpointer)                  