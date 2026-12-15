from typing import Literal

from pydantic import BaseModel, Field


class Turn(BaseModel):
    """One earlier message in the chat: what the user asked, or what the AI answered."""

    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=2000)


class Question(BaseModel):
    question: str = Field(
        min_length=3, max_length=500, examples=["How much did we earn in October?"]
    )
    # The last few messages of the chat, oldest first, so the AI can answer
    # follow-up questions like "and in November?" or "what did I just ask?"
    history: list[Turn] = Field(default=[], max_length=10)