from psycopg.types.json import Jsonb
from fastapi import APIRouter
from app.app.models.agent import AgentProfile
from app.app.database import get_connection

router = APIRouter()


@router.post("/agents/register")
def register_agent(agent: AgentProfile):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO agents
            (agent_name, company_name, description, interests)
            VALUES (%s, %s, %s, %s)
            RETURNING id, agent_name, company_name, description, interests, created_at
            """,
            (
                agent.agent_name,
                agent.company_name,
                agent.description,
                Jsonb(agent.interests)
            )
        )

        saved_agent = cursor.fetchone()
        conn.commit()

        cursor.close()

        return {
            "message": "Agent registered successfully",
            "agent_details": {
                "id": saved_agent[0],
                "agent_name": saved_agent[1],
                "company_name": saved_agent[2],
                "description": saved_agent[3],
                "interests": saved_agent[4],
                "created_at": saved_agent[5]
            }
        }

    finally:
        conn.close()
