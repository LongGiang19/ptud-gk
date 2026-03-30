from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime # Thêm thư viện này để lấy ngày hiện tại

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    password = Column(String)
    role = Column(String, default="user") # 'admin' hoặc 'user'
    
    # Thiết lập mối quan hệ: Một User có thể có nhiều Photo
    photos = relationship("Photo", back_populates="owner")

class Photo(Base):
    __tablename__ = "photos"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    description = Column(String, nullable=True) 
    image_url = Column(String)
    
    # --- CỘT MỚI THÊM ĐỂ LỌC NGÀY THÁNG ---
    # default=lambda sẽ tự động điền ngày hôm nay khi bạn upload ảnh mới
    created_at = Column(String, default=lambda: datetime.now().strftime("%Y-%m-%d"))
    
    # Khóa ngoại liên kết tới bảng users
    user_id = Column(Integer, ForeignKey("users.id"))
    
    # Thiết lập mối quan hệ ngược lại: Mỗi Photo thuộc về một User
    owner = relationship("User", back_populates="photos")