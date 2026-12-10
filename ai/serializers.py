from pydantic import BaseModel, Field


class Question(BaseModel):
    question: str = Field(
        min_length=3, max_length=500, examples=["How much did we earn in October?"]
    )