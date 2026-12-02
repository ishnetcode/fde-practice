# Day 8, Step 4: conversations. 
# the API is stateless: Claude remembers nothing between calls. 
# Now you'll see what that means in practice by building a small terminal chat, 
# and watching what it costs.
# Coveres the Messages API, system prompts, max_tokens and stop_reason, content blocks, stateless history and its cost, and how to estimate a customer's monthly bill.

from decimal import Decimal

import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()

SYSTEM = "You are an insurance underwriting assistant. Keep answers under three sentences."
# The same system prompt on every call. It isn't part of `messages`.

PRICE_PER_MILLION = {
    "standard": (Decimal("0.10"), Decimal("0.50")),
    "long_prompt": (Decimal("0.50"), Decimal("2.50")),
}
# (input price, output price) in USD per million tokens for claude-haiku-5-5.
# A dict of tuples. Keeping prices in ONE place means you update one line when they change.

LONG_PROMPT_THRESHOLD = 100_000

def call_cost(input_tokens: int, output_tokens: int) -> Decimal:
    tier = "long_prompt" if input_tokens > LONG_PROMPT_THRESHOLD else "standard"
    # Pick the price tier from the size of the PROMPT. The whole request is
    # billed at that tier, output included.

    input_price, output_price = PRICE_PER_MILLION[tier]
    # Unpack the tuple into two variables (Day 5 unpacking).

    return (input_tokens * input_price + output_tokens * output_price) / 1_000_000
    # Tokens × price per million, divided by a million. int × Decimal gives an exact Decimal.

messages: list[dict] = []
# The whole conversation, kept by YOUR code. This list IS the "memory".

total_cost = Decimal(0)

while True:
    # Loop until the user types quit, like `while (true) { ... break; }` in C#.

    user_text = input("You: ")
    # input() waits for a line from the keyboard, like Console.ReadLine().

    if user_text.strip().lower() in ("quit", "exit"):
        break

    messages.append({"role": "user", "content": user_text})
    # Add the new question to the history.

    response = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=300,
        system=SYSTEM,
        messages=messages,
        # The ENTIRE history is sent on every call, not just the new question.
    )
    
    cost = call_cost(response.usage.input_tokens, response.usage.output_tokens)
    total_cost += cost
    print(f"  [this turn: ${cost:.6f}, conversation so far: ${total_cost:.6f}]")

    # reply = response.content[0].text
    
    reply = "".join(block.text for block in response.content if block.type == "text")
    # Go through every block, keep only those whose type is "text", and join
    # their text together. Like:
    #   string.Concat(response.Content.Where(b => b.Type == "text").Select(b => b.Text))
    # Thinking blocks (and, from Day 10, tool-call blocks) are skipped safely.
    
    messages.append({"role": "assistant", "content": reply})
    
    # messages.append({"role": "assistant", "content": response.content})
    # Store the FULL list of blocks in the history, not just the text, so the
    # conversation keeps exactly what the model produced. The SDK accepts its
    # own block objects here. This matters even more when tool use arrives.
    # Add Claude's answer to the history too, so the next call includes it.
    # (Storing just the text works for plain conversations. Once tool use
    # arrives on Day 10, you'll store the full response.content instead.)

    print(f"Claude: {reply}")
    print(f"  [input tokens: {response.usage.input_tokens}, output tokens: {response.usage.output_tokens}]")
    # Show the token counts on every turn, so you can watch the cost change.