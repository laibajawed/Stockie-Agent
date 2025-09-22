from decouple import config
from agents import AsyncOpenAI, OpenAIChatCompletionsModel

gemini_api_key = config("GEMINI_API_KEY")
base_url = config("base_url")

gemini_client = AsyncOpenAI(
    api_key=gemini_api_key,
    base_url=base_url,
   
)                  
MODEL=OpenAIChatCompletionsModel(
        model="gemini-2.0-flash",
        openai_client=gemini_client,
    ) 