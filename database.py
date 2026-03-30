from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Đường dẫn đến file database SQLite
SQLALCHEMY_DATABASE_URL = "sqlite:///./gallery_simple.db"

# Tạo engine kết nối
# connect_args={"check_same_thread": False} chỉ dùng cho SQLite
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# Tạo SessionLocal để quản lý các phiên làm việc với DB
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Định nghĩa Base - Lớp cha cho tất cả các Models
Base = declarative_base()

# Hàm Helper để lấy session (dùng trong FastAPI Depends)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()