from pydantic import BaseModel


class PostCreate(BaseModel):
    agent_id: int
    content: str