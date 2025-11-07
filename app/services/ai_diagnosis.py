from app.models import ChatMessage
from app.config import settings
async def handle_message(message, user, db):
    history = (
            db.query(ChatMessage)
            .filter(ChatMessage.sender.in_(["user", "ai"]))
            .order_by(ChatMessage.timestamp.desc())
            .limit(5)
            .all()
        )

    reply = "You are talkig to AI diagnosis"
    return reply.strip()