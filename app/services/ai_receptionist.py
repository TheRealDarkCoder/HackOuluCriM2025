from app.models import ChatMessage
from app.config import settings
# import boto3
async def handle_message(message, user, db, session_id):
    history = (
            db.query(ChatMessage)
            .filter(ChatMessage.session_id == session_id, ChatMessage.sender.in_(["user", "ai"]))
            .order_by(ChatMessage.timestamp.desc())
            .limit(5)
            .all()
        )

    reply = "You are talkig to AI Receptionist"
    return reply.strip()

    
# async def handle_message(message, user, db):
#     # Use AWS Bedrock client
#     bedrock = boto3.client("bedrock-runtime", region_name=settings.AWS_REGION)
    
#     system_prompt = (
#         "You are MedAI Receptionist, a polite hospital front desk assistant. "
#         "You must not reveal patient information without proper authorization."
#     )

#     # Combine recent messages for context (basic few-shot memory)
#     history = (
#         db.query(ChatMessage)
#         .filter(ChatMessage.sender.in_(["user", "ai"]))
#         .order_by(ChatMessage.timestamp.desc())
#         .limit(5)
#         .all()
#     )

#     conversation = "\n".join(
#         [f"{m.sender.upper()}: {m.content}" for m in reversed(history)]
#     )

#     prompt = f"{system_prompt}\n\n{conversation}\nUSER: {message}\nAI:"
    
#     # Example Bedrock call
#     response = bedrock.invoke_model(
#         modelId="meta.llama3-70b-instruct",
#         contentType="application/json",
#         accept="application/json",
#         body=f'{{"prompt":"{prompt}"}}'
#     )

#     # Parse response
#     reply = response["body"].read().decode("utf-8")
#     return reply.strip()
