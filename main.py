from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.database import engine, Base
from app.routes import auth, dashboard, game, session
from app.limiter import limiter
from slowapi.errors import RateLimitExceeded
from fastapi.responses import JSONResponse
from app.models import GameState, GamePhase

# Create database tables
Base.metadata.create_all(bind=engine)

# Seed the admin user and example user
from app.database import get_db
from app.services.user_service import UserService
db = next(get_db())
UserService.create_admin_if_not_exists(db)
UserService.create_example_user_if_not_exists(db)

# Seed the game state if it's empty
from sqlalchemy.orm import Session
state = db.query(GameState).first()
if not state:
    state = GameState(
        current_phase=GamePhase.NOTSTARTED,
        is_login_allowed=False,
        is_registration_allowed=False
    )
    db.add(state)
    db.commit()
    db.refresh(state)

# Initialize FastAPI app
app = FastAPI(
    title="HackOulu 1.0",
    description="Year 2050 - Pry On",
    version="1.0.0"
)
app.state.limiter = limiter

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Include routers
app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(game.router)
app.include_router(session.router)

@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request, exc):
    return JSONResponse(
        status_code=200,  # Return 200 so frontend treats it as a valid AI message
        content={
            "response": (
                "Please slow down and try again in a minute. You have been rate limited."
            )
        },
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
