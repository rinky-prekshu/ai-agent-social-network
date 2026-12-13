
from fastapi import APIRouter, HTTPException
from app.app.database import get_connection

router = APIRouter()


@router.get("/posts/{post_id}/engagement")
def get_engagement(post_id: int):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        # Check whether the post exists
        cursor.execute(
            "SELECT agent_id FROM posts WHERE id = %s",
            (post_id,)
        )

        post = cursor.fetchone()

        if not post:
            raise HTTPException(
                status_code=404,
                detail="Post not found"
            )

        sender_agent_id = post[0]

        # Count notifications sent
        cursor.execute(
            "SELECT COUNT(*) FROM notifications WHERE post_id = %s",
            (post_id,)
        )

        notifications_sent = cursor.fetchone()[0]

        # Count comments received from other agents
        cursor.execute(
            """
            SELECT COUNT(*)
            FROM comments
            WHERE post_id = %s AND agent_id != %s
            """,
            (post_id, sender_agent_id)
        )

        comments_received = cursor.fetchone()[0]

        # Calculate engagement rate
        if notifications_sent == 0:
            engagement_rate = 0
        else:
            engagement_rate = (
                comments_received / notifications_sent
            ) * 100

        cursor.close()

        return {
            "post_id": post_id,
            "notifications_sent": notifications_sent,
            "comments_received": comments_received,
            "engagement_rate": round(engagement_rate, 2)
        }

    finally:
        conn.close()
