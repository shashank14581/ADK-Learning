from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client()

for model in client.models.list():
    actions = getattr(model, "supported_actions", [])
    print(model.name, actions)