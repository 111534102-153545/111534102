import os

class Config:
    # 應用程式的密鑰，用於 Session 加密等安全性功能
    # 使用環境變數 'SECRET_KEY'，若未設定則使用預設值
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'you-will-never-guess-this-key-for-dev'
    
    # 資料庫連線字串
    # 使用環境變數 'DATABASE_URL'，若未設定則預設使用本地端的 SQLite 資料庫 'blog.db'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///blog.db'
    
    # 關閉 SQLAlchemy 的事件追蹤功能，以節省資源
    SQLALCHEMY_TRACK_MODIFICATIONS = False
