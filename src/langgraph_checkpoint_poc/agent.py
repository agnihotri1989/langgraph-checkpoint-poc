from operator import add                   
from typing import Annotated, TypedDict   
from dotenv import load_dotenv
from google import genai
from langgraph.graph import END, START, StateGraph   

load_dotenv()
client = genai.Client()
MODEL_ID = "gemini-3.5-flash-lite"


class ChatState(TypedDict):                
    messages: Annotated[list[str], add]    


def assistant_node(state: ChatState) -> ChatState:                                      
    history = "\n".join(state["messages"])                                              
    prompt = f"Reply in 1 short sentence based on this chat:\n{history}"                
    reply = client.models.generate_content(model=MODEL_ID, contents=prompt).text or ""  
    return {"messages": [f"AI: {reply.strip()}"]}

def build_graph(checkpointer=None):                     
    builder = StateGraph(ChatState)                     
    builder.add_node("assistant", assistant_node)   
    builder.add_edge(START, "assistant")
    builder.add_edge("assistant", END)    
    return builder.compile(checkpointer=checkpointer)                                   



