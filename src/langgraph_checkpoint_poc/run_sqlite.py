import sys                                                               
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph_checkpoint_poc.agent import build_graph

config = {"configurable": {"thread_id": "customer-101"}}
user_msg = sys.argv[1] if len(sys.argv) > 1 else "Mera naam kya hai?"      

with SqliteSaver.from_conn_string("checkpoints.db") as checkpointer:
    graph = build_graph(checkpointer=checkpointer)
    result = graph.invoke(
        {"messages": [f"User: {user_msg}"]},                               
        config=config,
    )
    print("Reply:", result["messages"][-1])                                