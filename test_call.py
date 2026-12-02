from dotenv import load_dotenv
import anthropic
load_dotenv()
r = anthropic.Anthropic().messages.create(
    model="claude-haiku-4-5", max_tokens=50,
    messages=[{"role": "user", "content": "Say hi in 3 words"}])
print(r.content[0].text)