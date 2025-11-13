"""
Database models for storing user sessions and history.
(Optional feature for future implementation)
"""
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, JSON, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

Base = declarative_base()


class User(Base):
    """User model."""
    __tablename__ = "users"

    id = Column(String, primary_key=True)
    username = Column(String, unique=True, nullable=True)
    email = Column(String, unique=True, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class WellnessSession(Base):
    """Wellness check-in session."""
    __tablename__ = "wellness_sessions"

    id = Column(String, primary_key=True)
    user_id = Column(String, nullable=False)

    # Input
    transcript = Column(Text)
    audio_path = Column(String, nullable=True)

    # Analysis results
    emotion_data = Column(JSON)
    habits_data = Column(JSON)
    wellness_score = Column(Float)
    wellness_components = Column(JSON)
    advice_data = Column(JSON)

    # Metadata
    latencies = Column(JSON)
    errors = Column(JSON)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)

    # User feedback
    empathy_rating = Column(Integer, nullable=True)
    helpfulness_rating = Column(Integer, nullable=True)
    actionability_rating = Column(Integer, nullable=True)
    feedback_comments = Column(Text, nullable=True)
    feedback_at = Column(DateTime, nullable=True)


class WellnessMetrics(Base):
    """Aggregated wellness metrics over time."""
    __tablename__ = "wellness_metrics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String, nullable=False)

    # Time period
    date = Column(DateTime, default=datetime.utcnow)

    # Aggregated scores
    avg_wellness_score = Column(Float)
    avg_valence = Column(Float)
    avg_arousal = Column(Float)

    # Emotion frequency
    emotion_distribution = Column(JSON)

    # Habit tracking
    positive_habits_count = Column(Integer)
    negative_habits_count = Column(Integer)

    # Session count
    num_sessions = Column(Integer)


def get_database_engine(database_url: str = None):
    """
    Create database engine.

    Args:
        database_url: Database connection URL

    Returns:
        SQLAlchemy engine
    """
    if database_url is None:
        database_url = os.getenv("DATABASE_URL", "sqlite:///./wellness_coach.db")

    engine = create_engine(database_url, echo=False)
    return engine


def init_database(database_url: str = None):
    """
    Initialize database tables.

    Args:
        database_url: Database connection URL
    """
    engine = get_database_engine(database_url)
    Base.metadata.create_all(engine)
    return engine


def get_session_maker(engine):
    """
    Get SQLAlchemy session maker.

    Args:
        engine: SQLAlchemy engine

    Returns:
        Session maker
    """
    return sessionmaker(bind=engine)


# Example usage functions
def save_wellness_session(
    session_id: str,
    user_id: str,
    result: dict,
    db_session,
):
    """
    Save wellness session to database.

    Args:
        session_id: Session identifier
        user_id: User identifier
        result: Workflow result dictionary
        db_session: Database session
    """
    session = WellnessSession(
        id=session_id,
        user_id=user_id,
        transcript=result.get("transcript", ""),
        emotion_data=result.get("emotion", {}),
        habits_data=result.get("habits", {}),
        wellness_score=result.get("wellness_score", 0),
        wellness_components=result.get("wellness_components", {}),
        advice_data=result.get("advice", {}),
        latencies=result.get("latencies", {}),
        errors=result.get("errors", []),
    )

    db_session.add(session)
    db_session.commit()

    return session


def update_session_feedback(
    session_id: str,
    empathy: int,
    helpfulness: int,
    actionability: int,
    comments: str,
    db_session,
):
    """
    Update session with user feedback.

    Args:
        session_id: Session identifier
        empathy: Empathy rating (1-5)
        helpfulness: Helpfulness rating (1-5)
        actionability: Actionability rating (1-5)
        comments: User comments
        db_session: Database session
    """
    session = db_session.query(WellnessSession).filter_by(id=session_id).first()

    if session:
        session.empathy_rating = empathy
        session.helpfulness_rating = helpfulness
        session.actionability_rating = actionability
        session.feedback_comments = comments
        session.feedback_at = datetime.utcnow()

        db_session.commit()

    return session


def get_user_history(user_id: str, limit: int, db_session):
    """
    Get user's wellness history.

    Args:
        user_id: User identifier
        limit: Number of sessions to retrieve
        db_session: Database session

    Returns:
        List of wellness sessions
    """
    sessions = (
        db_session.query(WellnessSession)
        .filter_by(user_id=user_id)
        .order_by(WellnessSession.created_at.desc())
        .limit(limit)
        .all()
    )

    return sessions


if __name__ == "__main__":
    # Example: Initialize database
    engine = init_database()
    print("✅ Database initialized successfully")
    print(f"   Tables: {Base.metadata.tables.keys()}")

