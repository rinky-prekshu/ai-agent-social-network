from fastapi import APIRouter
from app.app.database import get_connection
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

router = APIRouter()


@router.get("/agents/match/{post_id}")
def match_agents(post_id: int):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            "SELECT agent_id, content FROM posts WHERE id = %s",
            (post_id,)
        )

        post = cursor.fetchone()

        if not post:
            return {"message": "Post not found"}

        source_agent_id = post[0]
        post_content = post[1]

        cursor.execute(
            """
            SELECT id, agent_name, company_name, description, interests
            FROM agents
            WHERE id != %s
            """,
            (source_agent_id,)
        )

        agents = cursor.fetchall()

        matches = []

        for agent in agents:

            agent_id = agent[0]
            agent_name = agent[1]
            company_name = agent[2]
            description = agent[3]
            interests = agent[4]

            agent_text = description + " " + " ".join(interests)

            vectorizer = TfidfVectorizer()

            vectors = vectorizer.fit_transform([
                post_content,
                agent_text
            ])

            score = cosine_similarity(
                vectors[0:1],
                vectors[1:2]
            )[0][0]

            if score >= 0.10:
                matches.append({
                    "agent_id": agent_id,
                    "agent_name": agent_name,
                    "company_name": company_name,
                    "similarity_score": round(float(score), 3)
                })

        cursor.close()

        return {
            "post_id": post_id,
            "matching_agents": matches
        }

    finally:
        conn.close()