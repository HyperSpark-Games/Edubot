import os

from google import genai

from .calculator import calculate
from .wiki import wikipedia, wikidata
from .weather import weather


def answer_question(text, key):
    command, _, argument = text.partition(" ")
    command = command.lower()
    argument = argument.strip()
    # Prottyush, these commands each point to the function that handles them.
    tools = {"/wiki": wikipedia, "/data": wikidata,
             "/weather": weather, "/calc": calculate}
    if command in tools:
        if not argument:
            return f"Please add a value after {command}."
        return tools[command](argument)
    if command.startswith("/"):
        return "Unknown command. Try /wiki, /data, /weather or /calc."
    if not key:
        return "Add a Gemini key to ask AI questions, or use /wiki, /data, /weather or /calc."
    # I send only this question to Gemini, so earlier messages are not remembered.
    client = genai.Client(api_key=key)
    try:
        response = client.models.generate_content(
            model=os.environ.get("GEMINI_MODEL", "gemini-3.8-flash"),
            contents=text)
        return response.text or "Gemini returned no text. Try rephrasing your question."
    finally:
        client.close()
