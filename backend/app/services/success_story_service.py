from sqlalchemy.orm import Session

from app.models.success_story_models import SuccessStory


def list_published(db: Session):
    return db.query(SuccessStory).filter(SuccessStory.is_published.is_(True)).order_by(SuccessStory.created_at.desc()).all()


def list_all(db: Session):
    return db.query(SuccessStory).order_by(SuccessStory.created_at.desc()).all()


def create(db: Session, payload: dict, is_sample: bool = False) -> SuccessStory:
    story = SuccessStory(is_sample=is_sample, **payload)
    db.add(story)
    db.commit()
    db.refresh(story)
    return story


def delete(db: Session, story_id) -> None:
    db.query(SuccessStory).filter(SuccessStory.id == story_id).delete()
    db.commit()
