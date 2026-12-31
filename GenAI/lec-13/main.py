from typing import Literal

import anthropic
from dotenv import find_dotenv, load_dotenv
from pydantic import BaseModel

load_dotenv(find_dotenv())
claude = anthropic.Anthropic()


# STEP 1: the empty form (the schema)
class Complaint(BaseModel):
    customer_name: str | None                 # None = the customer didn't say it
    problem: Literal["card", "loan", "transfer", "fees", "other"]
    amount: float | None
    currency: str | None
    urgency: Literal["low", "medium", "high"]
    summary: str


RULES = """Fill in the form from the customer's complaint.
If the customer didn't give a detail, use null. Never guess.
Urgency is high if money is missing or the customer can't pay for basic needs."""


# STEP 2: Claude reads the message and fills in the form
def read_complaint(text: str) -> Complaint | None:
    response = claude.messages.parse(
        model="claude-haiku-5-5",
        max_tokens=1500,
        system=RULES,
        messages=[{"role": "user", "content": text}],
        output_format=Complaint,              # the answer must fit this form
    )
    return response.parsed_output


if __name__ == "__main__":
    form = read_complaint(input("Complaint: "))
    if form is None:
        print("Claude couldn't fill in the form")
    else:
        print(form.model_dump_json(indent=2))