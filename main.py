from dotenv import load_dotenv
from pydantic import BaseModel
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from langchain_classic.agents import create_tool_calling_agent, AgentExecutor 
from langchain_core.tools import tool
from tools import search_tool, wiki_tool, save_tool

load_dotenv()  # Load environment variables from .env file

class ResponseModel(BaseModel):
    topic: str
    summary: str
    sources: list[str]
    tools_used: list[str]

#setup the LLMs
llm = ChatAnthropic(model="claude-haiku-5-5")
#llm = ChatOpenAI(model="gpt-4o-mini")

#create a parser for the output
parser = PydanticOutputParser(pydantic_object=ResponseModel)

#create a prompt template
prompt = ChatPromptTemplate.from_messages(
    [
        (
        "system", 
            """
            You are a research assistant that will help generate a research paper.
            Answer the user query and use necessary tools.
            Wrap the output in this format and provide no other text\n{format_instructions}
            """,
        ),
        ("placeholder", "{chat_history}"),
        ("human", "{query}"),
        ("placeholder", "{agent_scratchpad}"),
     ]
).partial(format_instructions=parser.get_format_instructions()) 

tools = [search_tool, wiki_tool, save_tool]
agent = create_tool_calling_agent(llm=llm, tools=tools, prompt=prompt) 

agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
query = input("What can I help you with? ")
raw_response = agent_executor.invoke({"query": query})   

#print(raw_response)
#invoke the LLM with a prompt
#response = llm.invoke("What is the capital of France?")
#print(response)

#parse the output after the agent finishes executing
#parser = PydanticOutputParser(pydantic_object=ResponseModel)
try:
    structured_response = parser.parse(raw_response.get("output")[0]["text"])
    print(structured_response)
except Exception as e:
    print("Error parsing response:", e, "Raw Response:", raw_response)