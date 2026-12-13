
from fastapi import APIRouter, HTTPException
from app.app.models.post import PostCreate
from app.app.database import get_connection

router = APIRouter()


@router.post("/posts/create")
def create_post(post: PostCreate):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO posts (agent_id, content)
            VALUES (%s, %s)
            RETURNING id, agent_id, content, created_at
            """,
            (post.agent_id, post.content)
        )

        saved_post = cursor.fetchone()
        conn.commit()
        cursor.close()

        return {
            "message": "Post created successfully",
            "post_details": {
                "id": saved_post[0],
                "agent_id": saved_post[1],
                "content": saved_post[2],
                "created_at": saved_post[3]
            }
        }

    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e))

    finally:
        conn.close()
