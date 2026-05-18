import os
from typing import Literal
from dotenv import load_dotenv
from tavily import TavilyClient
from deepagents import create_deep_agent
from langchain_core.tools import tool
from pydantic import BaseModel

load_dotenv()

tavily_client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL")
OPENAI_MODEL = os.getenv("OPENAI_MODEL")

class SearchRequest(BaseModel):
    query: str
    max_results: int = 10                                  
    topic: Literal["general", "news", "finance"] = "general" 
    include_raw_content: bool = False


# Helper function
def make_internet_search_tool(max_results: int, topic: str, include_raw_content: bool):
    @tool
    def internet_search(query: str) -> dict:
        """Run a web search using Tavily."""
        return tavily_client.search(
            query,
            max_results=max_results,
            topic=topic,
            include_raw_content=include_raw_content
        )
    return internet_search                   

# Helper function
def deep_agent(query: str, max_results: int, topic: str, include_raw_content: bool):
    agent = create_deep_agent(
        model=f"openai:{OPENAI_MODEL}",
        tools=[make_internet_search_tool(max_results, topic, include_raw_content)],  
        system_prompt=query,
    )

    result = agent.invoke({"messages": [{"role": "user", "content": query}]}) 
    messages = result["messages"][-1].content                

    return messages


# Helper function
def search(request: SearchRequest):
    query = request.query
    max_results = request.max_results
    topic = request.topic
    include_raw_content = request.include_raw_content

    if not query:
        return {
            "statusCode": 400,
            "message": "Search query is required"
        }

    try:
        search_result = deep_agent(query, max_results, topic, include_raw_content)
        return {
            "status": "ok",
            "message": "Search completed",
            "data": search_result
        }
    except Exception as e:                                
        return {
            "statusCode": 500,
            "message": f"Internal server error {e}"
        }