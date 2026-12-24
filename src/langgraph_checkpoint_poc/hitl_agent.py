from typing import TypedDict 
from langgraph.graph import START, END, StateGraph
from langgraph.types import interrupt
from langgraph_checkpoint_poc.agent import MODEL_ID, client              


class RefundState(TypedDict, total=False):  
    request: str                            
    draft_plan: str                         
    decision: str                           
    final_status: str    

def draft_refund_node(state: RefundState) -> RefundState:                                                   
    prompt = f"Summarize this refund request in 1 short sentence for manager approval: {state['request']}"  
    plan = client.models.generate_content(model=MODEL_ID, contents=prompt).text or ""                       
    return {"draft_plan": plan.strip()}        


def approval_gate_node(state: RefundState) -> RefundState:                                                
    decision = interrupt({"plan": state["draft_plan"]})                                                   
    return {"decision": str(decision).strip().lower()}

def finalize_refund_node(state: RefundState) -> RefundState:                   
    if state.get("decision") == "approve":                                     
        return {"final_status": f"✅ Refund Approved: {state['draft_plan']}"}  
    return {"final_status": "❌ Refund Rejected by Manager."}    

def build_hitl_graph(checkpointer=None):                    
    builder = StateGraph(RefundState)                       
    builder.add_node("draft", draft_refund_node)            
    builder.add_node("approval_gate", approval_gate_node)   
    builder.add_node("finalize", finalize_refund_node)    
    builder.add_edge(START, "draft")
    builder.add_edge("draft", "approval_gate")
    builder.add_edge("approval_gate", "finalize")
    builder.add_edge("finalize", END)  
    # builder.compile graph ko runnable banata hain
    return builder.compile(checkpointer=checkpointer)                                                        



uv run python -c "from langgraph.checkpoint.memory import InMemorySaver; from langgraph_checkpoint_poc.hitl_agent import build_hitl_graph; g = build_hitl_graph(InMemorySaver()); out = g.invoke({'request': 'Order #501 damaged, refund ₹2500'}, {'configurable': {'thread_id': 'test-1'}}); print('Paused at interrupt:', '__interrupt__' in out, '| Plan:', out['__interrupt__'][0].value)"
