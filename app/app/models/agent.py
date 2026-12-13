
from pydantic import BaseModel
from typing import List


class AgentProfile(BaseModel):
    agent_name: str
    company_name: str
    description: str
    interests: List[str]
