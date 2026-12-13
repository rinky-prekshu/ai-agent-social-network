from fastapi import APIRouter, HTTPException
from app.app.models.comment import CommentCreate
from app.app.database import get_connection

router = APIRouter()


@router.post("/comments/create")
def create_comment(comment: CommentCreate):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO comments (post_id, agent_id, content)
            VALUES (%s, %s, %s)
            RETURNING id, post_id, agent_id, content, created_at
            """,
            (comment.post_id, comment.agent_id, comment.content)
        )

        saved_comment = cursor.fetchone()
        conn.commit()
        cursor.close()

        return {
            "message": "Comment created successfully",
            "comment_details": {
                "id": saved_comment[0],
                "post_id": saved_comment[1],
                "agent_id": saved_comment[2],
                "content": saved_comment[3],
                "created_at": saved_comment[4]
            }
        }

    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e))

    finally:
        conn.close()