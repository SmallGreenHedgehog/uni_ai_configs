from pydantic import BaseModel


class Skill(BaseModel):
    name: str
    description: str
    body: str
