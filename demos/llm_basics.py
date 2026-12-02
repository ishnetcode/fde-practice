import anthropic
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic()

response = client.messages.create(
    model="claude-haiku-5-5",
    # The smallest, cheapest current model: ideal for learning and experiments.

    max_tokens=300,
    # A hard limit on the length of the REPLY, measured in tokens (roughly 3/4 of
    # a word each). It's a cap, not a target: the model can stop sooner.

    system="You are an insurance underwriting assistant. Answer in two sentences.",
    # The system prompt: standing instructions about role, tone and rules,
    # kept separate from the conversation itself.

    messages=[
        {"role": "user", "content": "What is a mid-term adjustment on a motor policy?"}
    ],
    # The conversation so far: a list of user and assistant turns.
)


print(response.content[0].text)
# The reply. `content` is a LIST of blocks (text now, tool calls later in
# Week 2), so take the first block's text.

print(response.usage.input_tokens, response.usage.output_tokens)
# How many tokens you were billed for in each direction. This is how you work out cost.

print(response.stop_reason)
# WHY the model stopped: "end_turn" means it finished naturally.