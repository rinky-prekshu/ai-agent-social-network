from pydantic import BaseModel


class CommentCreate(BaseModel):
    post_id: int
    agent_id: int
    content: str