"""Quest 1: a tool-using AI that checks if a website is dangerous.
The model can call ONE function, check_domain(), which reads blocklist.json.
"""
import json
import os
import sys
from urllib.parse import urlparse

from google import genai
from google.genai import types

MODEL = os.getenv("MODEL", "gemini-3.5-flash-lite")
client = genai.Client()  # reads GEMINI_API_KEY from the environment


# --- 1. The function the AI is allowed to call -------------------------------
def check_domain(domain: str) -> dict:
    with open("blocklist.json") as f:
        blocklist = json.load(f)
    # clean the input: "https://www.Site.com/login" -> "site.com"
    d = domain.strip().lower()
    if "//" in d:
        d = urlparse(d).netloc
    d = d.split("/")[0].removeprefix("www.")
    if d in blocklist:
        return {"domain": d, "in_blocklist": True, "reason": blocklist[d]}
    return {"domain": d, "in_blocklist": False, "reason": "Not found in local blocklist"}


# --- 2. Describe the function to the AI (name, purpose, inputs) --------------
domain_tool = types.Tool(
    function_declarations=[
        types.FunctionDeclaration(
            name="check_domain",
            description="Check whether a website domain is in the local list of known phishing sites.",
            parameters={
                "type": "object",
                "properties": {"domain": {"type": "string", "description": "Domain or URL, e.g. 'example.com'"}},
                "required": ["domain"],
            },
        )
    ]
)
config = types.GenerateContentConfig(
    tools=[domain_tool],
    # We run the loop ourselves so every step is visible
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)


# --- 3. The tool-use loop ----------------------------------------------------
def run(question: str) -> None:
    print(f"[1] User asks: {question}")
    contents = [types.Content(role="user", parts=[types.Part(text=question)])]

    while True:
        # Step A: send the question + tool list to the model
        response = client.models.generate_content(model=MODEL, contents=contents, config=config)

        # Step B: if the model did not ask for a tool, it is done
        calls = response.function_calls
        if not calls:
            print(f"[4] Final answer: {response.text}")
            return

        # Step C: the model asked for a tool; keep its message in the history
        contents.append(response.candidates[0].content)

        # Step D: run the requested function ourselves
        parts = []
        for call in calls:
            print(f"[2] Model wants to call {call.name}({dict(call.args)})")
            output = check_domain(**call.args)
            print(f"[3] Our function returned: {output}")
            parts.append(types.Part.from_function_response(name=call.name, response={"result": output}))

        # Step E: send the result back, then loop so the model can use it
        contents.append(types.Content(role="user", parts=parts))


if __name__ == "__main__":
    run(" ".join(sys.argv[1:]) or "Is paypal-login-verify.xyz safe?")
