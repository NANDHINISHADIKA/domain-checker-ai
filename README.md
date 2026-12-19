Domain Checker AI: My First Tool-Using AI

An AI model that can call one function, check_domain(), to find out if a website is a known phishing site. The function reads a local file, blocklist.json.

I chose a phishing example because I work on phishing detection in my AI & Data Science studies.

Run it
bash
pip install -r requirements.txt
set GEMINI_API_KEY=your-key        # Windows CMD (use export on Mac/Linux)
python agent.py "Is paypal-login-verify.xyz safe?"
python agent.py "Can I trust google.com?"

The default model is gemini-3.5-flash-lite. To use another one: set MODEL=model-name.

The tool-use loop, step by step
Write the function. check_domain(domain) cleans the input (removes https://, www., paths) and looks it up in blocklist.json. The AI cannot open files, so it must ask us to run this.
Describe the tool. FunctionDeclaration tells the model the function name, what it does, and what input it needs.
Send the question. generate_content(...) sends the user's question and the tool description to the model.
Model decides. If it needs data, it does not guess. It replies with a function_call, e.g. check_domain(domain="paypal-login-verify.xyz").
Our code runs the function. We read response.function_calls, run check_domain, and get the result.
Send the result back. We return a function_response to the model.
Model answers. The loop repeats. When the model needs no more tools, it writes the final answer in plain language and the loop stops.
Question -> Model -> "call check_domain" -> Our code runs it -> result -> Model -> Final answer
Example output
[1] User asks: Is paypal-login-verify.xyz safe?
[2] Model wants to call check_domain({'domain': 'paypal-login-verify.xyz'})
[3] Our function returned: {'domain': 'paypal-login-verify.xyz', 'in_blocklist': True, 'reason': 'Fake PayPal login page'}
[4] Final answer: No, paypal-login-verify.xyz is not safe. It is flagged as a fake PayPal login page. Do not click the link or enter any details.

Screenshot of my run

Edge case

If a domain is not in the list, the function says so, and the AI explains that "not listed" does not mean "safe".

What I learned
An AI model cannot read files or run code by itself. It can only ask my program to run a function for it.
In the tool-use loop, the model asks for a tool call, my code runs it, and I send the result back so the model can write the final answer.
The model decides when to use the tool, and my function decides what data comes back.
A site that is "not in the blocklist" is not automatically safe, so the answer should always explain the limits of the data.
I fixed a "model not found" error by switching to a newer Gemini model and learned that model names change over time.
Files
agent.py: script and loop
blocklist.json: local list of bad domains
requirements.txt: dependencies