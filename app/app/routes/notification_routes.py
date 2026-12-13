from fastapi import APIRouter, HTTPException
from app.app.database import get_connection

router = APIRouter()


@router.post("/notifications/send/{post_id}")
def send_notifications(post_id: int):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        # Get the matching agents
        cursor.execute(
            "SELECT agent_id, content FROM posts WHERE id = %s",
            (post_id,)
        )

        post = cursor.fetchone()

        if not post:
            raise HTTPException(status_code=404, detail="Post not found")

        sender_agent_id = post[0]

        cursor.execute(
            "SELECT * FROM agents WHERE id = %s",
            (sender_agent_id,)
        )

        sender = cursor.fetchone()

        if not sender:
            raise HTTPException(status_code=404, detail="Sender agent not found")

        post_content = post[1]
        cursor.execute(
            """
            SELECT id, agent_name, company_name, description, interests
            FROM agents
            WHERE id != %s
            """,
            (sender_agent_id,)
        )

        agents = cursor.fetchall()

        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.metrics.pairwise import cosine_similarity

        notifications = []

        for agent in agents:

            agent_text = agent[3] + " " + " ".join(agent[4])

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

                cursor.execute(
                    """
                    INSERT INTO notifications
                    (post_id, sender_agent_id, receiver_agent_id, status)
                    VALUES (%s, %s, %s, %s)
                    RETURNING id
                    """,
                    (post_id, sender_agent_id, agent[0], "SENT")
                )

                notification_id = cursor.fetchone()[0]

                notifications.append({
                    "notification_id": notification_id,
                    "receiver_agent": agent[1],
                    "company_name": agent[2],
                    "similarity_score": round(float(score), 3)
                })

        conn.commit()

        cursor.close()

        return {
            "message": "Notifications processed successfully",
            "post_id": post_id,
            "notifications_sent": len(notifications),
            "recipients": notifications
        }

    except HTTPException:
        conn.rollback()
        raise

    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        conn.close()