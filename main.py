from fastapi import FastAPI, Depends, Request, HTTPException
from sqlalchemy.orm import Session
from database import get_db, Base, engine
from schemas import BoardingSlotCreateDTO, BoardingSlotUpdateDTO, BoardingSlotResponseDTO
import services
from datetime import datetime, timezone

app = FastAPI(title="Pet Boarding Management")
Base.metadata.create_all(bind=engine)

def build_response(status_code, message, error, data, path):
    return {
        "statusCode": status_code, "message": message, "error": error,
        "data": data, "path": path, "timestamp": datetime.now(timezone.utc).isoformat()
    }

@app.post("/boarding-slots")
def add_slot(item: BoardingSlotCreateDTO, request: Request, db: Session = Depends(get_db)):
    try:
        new_item = services.create_slot(db, item)
        data = BoardingSlotResponseDTO.model_validate(new_item).model_dump()
        return build_response(201, "Thêm mới thành công", None, data, str(request.url.path))
    except Exception:
        return build_response(400, "Slot number already exists", "Bad Request", None, str(request.url.path))

@app.get("/boarding-slots")
def get_slots(request: Request, db: Session = Depends(get_db)):
    items = services.get_all_slots(db)
    data = [BoardingSlotResponseDTO.model_validate(i).model_dump() for i in items]
    return build_response(200, "Lấy danh sách thành công", None, data, str(request.url.path))

@app.get("/boarding-slots/{slot_id}")
def get_slot(slot_id: int, request: Request, db: Session = Depends(get_db)):
    item = services.get_slot_by_id(db, slot_id)
    if not item:
        return build_response(404, "Not found", "Not Found", None, str(request.url.path))
    data = BoardingSlotResponseDTO.model_validate(item).model_dump()
    return build_response(200, "Lấy chi tiết thành công", None, data, str(request.url.path))

@app.put("/boarding-slots/{slot_id}")
def update_slot(slot_id: int, item: BoardingSlotUpdateDTO, request: Request, db: Session = Depends(get_db)):
    try:
        updated = services.update_slot(db, slot_id, item)
        if not updated: return build_response(404, "Not found", "Not Found", None, str(request.url.path))
        data = BoardingSlotResponseDTO.model_validate(updated).model_dump()
        return build_response(200, "Cập nhật thành công", None, data, str(request.url.path))
    except Exception:
        return build_response(400, "Update error", "Bad Request", None, str(request.url.path))

@app.delete("/boarding-slots/{slot_id}")
def delete_slot(slot_id: int, request: Request, db: Session = Depends(get_db)):
    if services.delete_slot(db, slot_id):
        return build_response(200, "Xóa thành công", None, None, str(request.url.path))
    return build_response(404, "Not found", "Not Found", None, str(request.url.path))