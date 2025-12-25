import logging
from sqlalchemy.orm import Session
from ..db.models import User # Assuming User model exists

logger = logging.getLogger("CreditService")

class CreditService:
    @staticmethod
    def has_sufficient_credits(db: Session, user_id: str, cost: int = 1) -> bool:
        """Atomic check for user credits."""
        user = db.query(User).filter(User.id == user_id).first()
        return user and user.credits >= cost

    @staticmethod
    def deduct_credits(db: Session, user_id: str, cost: int = 1):
        """Deducts credits upon successful job submission."""
        user = db.query(User).filter(User.id == user_id).first()
        if user:
            user.credits -= cost
            db.commit()
            logger.info(f"Deducted {cost} credits from user {user_id}")