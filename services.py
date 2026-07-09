from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from models import BoardingSlot
from schemas import BoardingSlotCreateDTO, BoardingSlotUpdateDTO

def create_slot(db: Session, slot: BoardingSlotCreateDTO):
    try:
        new_slot = BoardingSlot(**slot.model_dump())
        db.add(new_slot)
        db.commit()
        db.refresh(new_slot)
        return new_slot
    except IntegrityError:
        db.rollback()
        raise # Để main.py bắt và trả về 400
    except SQLAlchemyError:
        db.rollback()
        raise

def get_all_slots(db: Session):
    return db.query(BoardingSlot).all()

def get_slot_by_id(db: Session, slot_id: int):
    return db.query(BoardingSlot).filter(BoardingSlot.id == slot_id).first()

def update_slot(db: Session, slot_id: int, slot_data: BoardingSlotUpdateDTO):
    try:
        db_slot = get_slot_by_id(db, slot_id)
        if not db_slot: return None
        update_data = slot_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_slot, key, value)
        db.commit()
        db.refresh(db_slot)
        return db_slot
    except IntegrityError:
        db.rollback()
        raise
    except SQLAlchemyError:
        db.rollback()
        raise

def delete_slot(db: Session, slot_id: int):
    try:
        db_slot = get_slot_by_id(db, slot_id)
        if not db_slot: return None
        db.delete(db_slot)
        db.commit()
        return True
    except SQLAlchemyError:
        db.rollback()
        raise