from langchain.agents import create_agent
from model_tools import ALL_TOOLS
from prompts.system_prompt import  SYSTEM_PROMPT
from config.model_config import MODEL_NAME

def main():

    agent = create_agent(
        model = MODEL_NAME,
        tools = ALL_TOOLS,
        system_prompt= SYSTEM_PROMPT
    )

    for step in agent.stream(
        {"messages": [{"role": "user", "content": "mevcut projedeki agent'a verilen user prompt'u nedir?"}]},
        stream_mode="updates"
    ):
        update = list(step.values())[0]
        update["messages"][-1].pretty_print()

if __name__ == "__main__":
    main()
