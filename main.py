from langchain.agents import create_agent
from model_tools import ALL_TOOLS
from prompts.system_prompt import  SYSTEM_PROMPT
from config.model_config import MODEL_NAME
from pprint import pprint

def main():

    model = create_agent(
        model = MODEL_NAME,
        tools = ALL_TOOLS,
        system_prompt= SYSTEM_PROMPT
    )

    result = model.invoke(
        {"messages": [{"role": "user", "content": "Şu an bulunduğum proje dizininde hangi klasörler var (içeriklerine gerek yok sadece klasörler)?"}]}
    )
    pprint(result)

if __name__ == "__main__":
    main()
