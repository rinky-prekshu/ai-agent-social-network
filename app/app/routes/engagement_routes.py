
from fastapi import APIRouter, HTTPException
from app.app.database import get_connection

router = APIRouter()


@router.get("/engagement/{post_id}")
def get_engagement(post_id: int):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        # Count notifications sent for this post
        cursor.execute(
            "SELECT COUNT(*) FROM notifications WHERE post_id = %s",
            (post_id,)
        )

        notifications_sent = cursor.fetchone()[0]

        # Count comments received for this post
        cursor.execute(
            "SELECT COUNT(*) FROM comments WHERE post_id = %s",
            (post_id,)
        )

        comments_received = cursor.fetchone()[0]

        # Calculate engagement rate safely
        if notifications_sent == 0:
            engagement_rate = 0
        else:
            engagement_rate = round(
                (comments_received / notifications_sent) * 100, 2
            )

        cursor.close()

        return {
            "post_id": post_id,
            "notifications_sent": notifications_sent,
            "comments_received": comments_received,
            "engagement_rate": engagement_rate
        }

    finally:
        conn.close()
