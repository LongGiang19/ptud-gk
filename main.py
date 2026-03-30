import os, shutil
from fastapi import FastAPI, Request, Form, UploadFile, File, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from datetime import datetime
import models, database

# 1. Khởi tạo Database
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI()
templates = Jinja2Templates(directory="templates")

# Cấu hình thư mục chứa ảnh
UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR): 
    os.makedirs(UPLOAD_DIR)
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

# 2. TỰ ĐỘNG TẠO ADMIN (Nếu chưa có)
def create_admin_if_not_exists():
    db = database.SessionLocal()
    admin = db.query(models.User).filter(models.User.username == "admin").first()
    if not admin:
        new_admin = models.User(username="admin", password="123", role="admin")
        db.add(new_admin)
        db.commit()
    db.close()

create_admin_if_not_exists()

# 3. HELPER FUNCTIONS
def get_current_user(request: Request, db: Session = Depends(database.get_db)):
    user_id = request.cookies.get("user_id")
    if not user_id: return None
    try:
        return db.query(models.User).filter(models.User.id == int(user_id)).first()
    except:
        return None

def get_dir_size(path='.'):
    total_size = 0
    for dirpath, dirnames, filenames in os.walk(path):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            total_size += os.path.getsize(fp)
    return round(total_size / (1024 * 1024), 2)

# --- ROUTES CHÍNH (HOME) ---

@app.get("/", response_class=HTMLResponse)
async def home(
    request: Request, 
    db: Session = Depends(database.get_db), 
    search: str = None, 
    page: int = 1,
    sort: str = "newest",
    date: str = None 
):
    user = get_current_user(request, db)
    if not user: return RedirectResponse(url="/login")
    
    PER_PAGE = 8 
    offset = (page - 1) * PER_PAGE
    query = db.query(models.Photo)
    
    if user.role != "admin":
        query = query.filter(models.Photo.user_id == user.id)
    
    if date:
        query = query.filter(models.Photo.created_at == date)
    
    if search:
        search_filter = f"%{search}%"
        query = query.filter((models.Photo.title.like(search_filter)) | (models.Photo.description.like(search_filter)))

    if sort == "oldest":
        query = query.order_by(models.Photo.id.asc())
    elif sort == "alpha":
        query = query.order_by(models.Photo.title.asc())
    else:
        query = query.order_by(models.Photo.id.desc())
    
    total_photos = query.count()
    total_pages = (total_photos + PER_PAGE - 1) // PER_PAGE
    photos = query.offset(offset).limit(PER_PAGE).all()
    
    return templates.TemplateResponse(
        request=request, 
        name="index.html", 
        context={
            "photos": photos, "current_user": user, "search_query": search,
            "current_page": page, "total_pages": total_pages, "current_sort": sort, "current_date": date
        }
    )

# --- AUTHENTICATION ROUTES (CẬP NHẬT TẠI ĐÂY) ---

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    # ĐÃ CẬP NHẬT: Trả về file login.html thay vì HTML text
    return templates.TemplateResponse("login.html", {"request": request})

@app.post("/login")
async def login(
    username: str = Form(...), # ĐÃ CẬP NHẬT: Khớp với name="username" trong HTML
    password: str = Form(...), # ĐÃ CẬP NHẬT: Khớp với name="password" trong HTML
    db: Session = Depends(database.get_db)
):
    user = db.query(models.User).filter(models.User.username == username, models.User.password == password).first()
    if not user: 
        return HTMLResponse("Sai tài khoản hoặc mật khẩu! <a href='/login'>Thử lại</a>")
    
    res = RedirectResponse(url="/", status_code=303)
    res.set_cookie(key="user_id", value=str(user.id))
    return res

@app.get("/logout")
async def logout():
    res = RedirectResponse(url="/login")
    res.delete_cookie("user_id")
    return res

@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse(request=request, name="register.html", context={})

@app.post("/register")
async def register(username: str = Form(...), password: str = Form(...), db: Session = Depends(database.get_db)):
    existing = db.query(models.User).filter(models.User.username == username).first()
    if existing: return HTMLResponse("Tên này đã tồn tại! <a href='/register'>Quay lại</a>")
    new_user = models.User(username=username, password=password, role="user")
    db.add(new_user)
    db.commit()
    return RedirectResponse(url="/login", status_code=303)

# --- ADMIN ROUTES ---

@app.get("/admin/dashboard", response_class=HTMLResponse)
async def admin_dashboard(request: Request, db: Session = Depends(database.get_db), user_search: str = None):
    user = get_current_user(request, db)
    if not user or user.role != "admin": return RedirectResponse(url="/")

    total_users = db.query(models.User).count()
    total_photos = db.query(models.Photo).count()
    today_str = datetime.now().strftime("%Y-%m-%d")
    photos_today = db.query(models.Photo).filter(models.Photo.created_at == today_str).count()
    storage_used = get_dir_size(UPLOAD_DIR)

    user_query = db.query(models.User)
    if user_search:
        user_query = user_query.filter(models.User.username.like(f"%{user_search}%"))
    
    users = user_query.all()
    user_list = []
    for u in users:
        p_count = db.query(models.Photo).filter(models.Photo.user_id == u.id).count()
        user_list.append({"info": u, "photo_count": p_count})

    return templates.TemplateResponse(request=request, name="admin_dashboard.html", context={
        "current_user": user, "total_users": total_users, "total_photos": total_photos,
        "photos_today": photos_today, "storage_used": storage_used, 
        "user_list": user_list, "user_search": user_search
    })

@app.get("/admin/delete-user/{target_id}")
async def delete_user(target_id: int, request: Request, db: Session = Depends(database.get_db)):
    admin = get_current_user(request, db)
    if not admin or admin.role != "admin" or admin.id == target_id:
        return RedirectResponse(url="/admin/dashboard")

    target_user = db.query(models.User).filter(models.User.id == target_id).first()
    if target_user:
        photos = db.query(models.Photo).filter(models.Photo.user_id == target_id).all()
        for p in photos:
            file_path = p.image_url.lstrip("/")
            if os.path.exists(file_path): os.remove(file_path)
            db.delete(p)
        db.delete(target_user)
        db.commit()
    return RedirectResponse(url="/admin/dashboard")

@app.get("/admin/user/{target_id}", response_class=HTMLResponse)
async def view_user_photos(target_id: int, request: Request, db: Session = Depends(database.get_db)):
    admin = get_current_user(request, db)
    if not admin or admin.role != "admin": return RedirectResponse(url="/")

    target_user = db.query(models.User).filter(models.User.id == target_id).first()
    if not target_user: return RedirectResponse(url="/admin/dashboard")

    photos = db.query(models.Photo).filter(models.Photo.user_id == target_id).order_by(models.Photo.id.desc()).all()

    return templates.TemplateResponse(request=request, name="admin_user_view.html", context={
        "current_user": admin, "target_user": target_user, "photos": photos
    })

# --- PHOTO MANAGEMENT ROUTES ---

@app.post("/upload")
async def upload(request: Request, title: str = Form(...), description: str = Form(None), file: UploadFile = File(...), db: Session = Depends(database.get_db)):
    user = get_current_user(request, db)
    if not user: return RedirectResponse(url="/login")
    
    filename = f"{user.id}_{datetime.now().timestamp()}_{file.filename}"
    file_path = os.path.join(UPLOAD_DIR, filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    new_photo = models.Photo(
        title=title, 
        description=description, 
        image_url=f"/{UPLOAD_DIR}/{filename}", 
        user_id=user.id, 
        created_at=datetime.now().strftime("%Y-%m-%d")
    )
    db.add(new_photo)
    db.commit()
    return RedirectResponse(url="/", status_code=303)

@app.get("/delete/{photo_id}")
async def delete(request: Request, photo_id: int, db: Session = Depends(database.get_db)):
    user = get_current_user(request, db)
    if not user: return RedirectResponse(url="/login")
    
    photo = db.query(models.Photo).filter(models.Photo.id == photo_id).first()
    if photo and (user.role == "admin" or photo.user_id == user.id):
        file_path = photo.image_url.lstrip("/")
        if os.path.exists(file_path): os.remove(file_path)
        db.delete(photo)
        db.commit()
    return RedirectResponse(url="/", status_code=303)

@app.get("/edit/{photo_id}", response_class=HTMLResponse)
async def edit_page(request: Request, photo_id: int, db: Session = Depends(database.get_db)):
    user = get_current_user(request, db)
    if not user: return RedirectResponse(url="/login")
    
    photo = db.query(models.Photo).filter(models.Photo.id == photo_id).first()
    if not photo or (user.role != "admin" and photo.user_id != user.id): 
        return RedirectResponse(url="/")
        
    return templates.TemplateResponse(request=request, name="edit.html", context={"photo": photo})

@app.post("/edit/{photo_id}")
async def edit_photo(photo_id: int, title: str = Form(...), description: str = Form(None), db: Session = Depends(database.get_db), request: Request = None):
    user = get_current_user(request, db)
    if not user: return RedirectResponse(url="/login")
    
    photo = db.query(models.Photo).filter(models.Photo.id == photo_id).first()
    if photo and (user.role == "admin" or photo.user_id == user.id):
        photo.title = title
        photo.description = description
        db.commit()
    return RedirectResponse(url="/", status_code=303)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)