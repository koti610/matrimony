"""Seeds two placeholder success-story entries so the page isn't empty
on a fresh install. Both are marked is_sample=True and say so in their
own text - they use the site's illustrated couple graphic rather than a
photo (see frontend SuccessStoriesPage.jsx), specifically so nothing
here could be mistaken for a real member's photo or a real testimonial.
Replace/delete these from the admin panel once real stories exist.

    docker compose exec backend python -m app.scripts.seed_success_stories
"""
from app.core.database import SessionLocal
from app.models.success_story_models import SuccessStory

SAMPLES = [
    dict(
        couple_names="Sample Story", city=None, wedding_year=None,
        story_text=(
            "This is a placeholder so you can see how the Success Stories page looks. "
            "Replace it with a real couple's story from the admin panel once you have one - "
            "this entry is not a real testimonial."
        ),
    ),
    dict(
        couple_names="Sample Story", city=None, wedding_year=None,
        story_text=(
            "Another placeholder entry. Success stories build trust with new visitors, "
            "so it's worth asking married members if they'd be willing to share theirs "
            "once the platform has real matches to point to."
        ),
    ),
]


def run() -> None:
    db = SessionLocal()
    try:
        if db.query(SuccessStory).filter(SuccessStory.is_sample.is_(True)).count() > 0:
            print("Sample success stories already exist - skipping.")
            return
        for data in SAMPLES:
            db.add(SuccessStory(is_sample=True, **data))
        db.commit()
        print(f"Seeded {len(SAMPLES)} sample success stories (is_sample=True).")
    finally:
        db.close()


if __name__ == "__main__":
    run()
