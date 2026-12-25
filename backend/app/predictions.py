from sqlalchemy.orm import Session
from app.models import Ball, Prediction

BUCKETS = ["0-5", "6-10", "11+"]

def bucket_of(runs: int) -> str:
    if runs <= 5:
        return "0-5"
    if runs <= 10:
        return "6-10"
    return "11+"

def open_over(db: Session, match_id: str):
    """Agli over jiske liye prediction lag sakta hai. Uski pehli ball aate hi ye aage khisak jaata hai, yahi lock hai."""
    last = (db.query(Ball).filter(Ball.match_id == match_id)
              .order_by(Ball.seq.desc()).first())
    if last is None:
        return (1, 0)
    return (last.innings, last.over + 1)

def settle_over(db: Session, match_id: str, innings: int, over: int):
    """Over ke 6 legal balls poore hone pe predictions score karo. Ek baar hi score hota hai."""
    balls = db.query(Ball).filter_by(match_id=match_id, innings=innings, over=over).all()
    if sum(b.is_legal for b in balls) < 6:
        return
    runs = sum(b.runs + (1 if b.extras in ("wide", "noball") else 0) for b in balls)
    actual = BUCKETS.index(bucket_of(runs))

    preds = (db.query(Prediction)
               .filter(Prediction.match_id == match_id,
                       Prediction.innings == innings,
                       Prediction.over == over,
                       Prediction.points.is_(None)).all())
    for p in preds:
        diff = abs(BUCKETS.index(p.bucket) - actual)
        p.points = 10 if diff == 0 else 3 if diff == 1 else 0
    db.commit()