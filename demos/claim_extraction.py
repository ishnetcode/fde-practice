from datetime import date
from enum import Enum

import anthropic
from dotenv import load_dotenv
from pydantic import BaseModel, Field

load_dotenv()
client = anthropic.Anthropic()


class IncidentType(str, Enum):
    # The same enum pattern as CoverType on Day 2. The model can ONLY pick one
    # of these values, because the schema lists them.
    COLLISION = "collision"
    THEFT = "theft"
    FIRE = "fire"
    WEATHER = "weather"
    OTHER = "other"


class ClaimExtraction(BaseModel):
    # The shape you want back. It's sent to the API as a JSON schema, so the
    # descriptions below are effectively part of your prompt: write them carefully.

    policy_number: str | None = Field(
        description="The policy number exactly as written, or null if the email doesn't contain one"
    )
    # `str | None`: the model is ALLOWED to say "not found". Without the None
    # option, it would be forced to produce a value even when there isn't one.

    claimant_name: str = Field(description="Full name of the person making the claim")

    incident_date: date | None = Field(
        description="Date the incident happened, or null if not stated"
    )

    incident_type: IncidentType

    anyone_injured: bool = Field(description="True only if the email says someone was hurt")

    summary: str = Field(description="One sentence using only facts stated in the email; don't add details")


EMAIL = """Hi,
I'm writing about my car insurance, policy. On Tuesday 10th November, 2025
someone reversed into my Corolla in the Tesco car park in Norwich. Nobody was hurt
but the rear bumper is smashed. The other driver gave me their details.
Thanks, Priya Shah"""


response = client.messages.parse(
    model="claude-haiku-5-5",
    max_tokens=1024,
    messages=[{"role": "user", "content": f"Extract the claim details from this email:\n\n{EMAIL}"}],
    output_format=ClaimExtraction,
    # Pass the Pydantic CLASS itself (not an instance). The SDK converts it to a
    # JSON schema, sends it, and validates the reply against it.
)

claim = response.parsed_output
# A real ClaimExtraction object, already validated by Pydantic.
# Not a string and not a dict: no json.loads() needed.

print(claim)
print(type(claim.incident_date), claim.incident_type)
# incident_date is a real `date`, and incident_type a real IncidentType member,
# the same type conversion you saw on Day 2.