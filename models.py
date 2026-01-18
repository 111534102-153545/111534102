from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

# 初始化 SQLAlchemy 物件
db = SQLAlchemy()

# 建立 User 模型，繼承 UserMixin 以支援 Flask-Login
class User(UserMixin, db.Model):
    # 定義資料表欄位
    id = db.Column(db.Integer, primary_key=True) # 使用者 ID (主鍵)
    username = db.Column(db.String(64), index=True, unique=True, nullable=False) # 使用者名稱 (唯一值)
    password_hash = db.Column(db.String(128)) # 密碼雜湊值 (不儲存明碼)
    is_admin = db.Column(db.Boolean, default=False) # 是否為管理員的標記

    def __repr__(self):
        return f'<User {self.username}>'

# 建立 Post (文章) 模型
class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True) # 文章 ID
    title = db.Column(db.String(140), nullable=False) # 文章標題
    content = db.Column(db.Text, nullable=False) # 文章內容 (長文字)
    summary = db.Column(db.String(300)) # 文章摘要
    created_at = db.Column(db.DateTime, index=True, default=datetime.utcnow) # 建立時間
    category = db.Column(db.String(64), index=True) # 文章分類
    
    # 建立與 Comment (留言) 的關聯
    # backref='post' 讓 Comment 物件可以用 comment.post 存取對應的文章
    # cascade="all, delete-orphan" 確保刪除文章時，相關留言也會一併刪除
    comments = db.relationship('Comment', backref='post', lazy='dynamic', cascade="all, delete-orphan")

    def __repr__(self):
        return f'<Post {self.title}>'

# 建立 Comment (留言) 模型
class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True) # 留言 ID
    content = db.Column(db.String(500), nullable=False) # 留言內容
    created_at = db.Column(db.DateTime, index=True, default=datetime.utcnow) # 留言時間
    author_name = db.Column(db.String(64), default='Guest') # 留言者名稱
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'), nullable=False) # 關聯的文章 ID (外鍵)

    def __repr__(self):
        return f'<Comment {self.content[:20]}...>'
