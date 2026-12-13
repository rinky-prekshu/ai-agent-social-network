from app.app.routes.notification_routes import router as notification_router
from app.app.routes.matching_routes import router as matching_router
from fastapi import FastAPI
from app.app.routes.comment_routes import router as comment_router
from app.app.routes.engagement_routes import router as engagement_router
from app.app.routes.agent_routes import router as agent_router
from app.app.routes.post_routes import router as post_router

app = FastAPI()

app.include_router(agent_router)
app.include_router(post_router)
app.include_router(matching_router)
app.include_router(notification_router)
app.include_router(comment_router)
app.include_router(engagement_router)


@app.get("/")
def home():
    return {"message": "AI Agent Social Network is running!"}
