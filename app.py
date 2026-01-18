from flask import Flask, render_template, flash, redirect, url_for, request, abort
from flask_login import LoginManager, current_user, login_user, logout_user, login_required
from config import Config
from models import db, User, Post, Comment
from forms import LoginForm, PostForm, CommentForm, SearchForm, RegistrationForm
from werkzeug.security import generate_password_hash, check_password_hash # 匯入密碼加解密工具
from sqlalchemy import or_

# 初始化 Flask 應用程式
app = Flask(__name__)
# 載入設定檔
app.config.from_object(Config)

# 初始化資料庫
db.init_app(app)

# 初始化登入管理員
login = LoginManager(app)
# 設定未登入時導向的頁面
login.login_view = 'login'

# 使用者載入函式 (Flask-Login 需要)
@login.user_loader
def load_user(id):
    return User.query.get(int(id))

# 首頁路由
@app.route('/')
def index():
    # 查詢所有文章，依照建立時間倒序排列
    posts = Post.query.order_by(Post.created_at.desc()).all()
    return render_template('home.html', posts=posts)

# 關於頁面路由
@app.route('/about')
def about():
    return render_template('about.html')

# 登入路由 (支援 GET 和 POST)
@app.route('/login', methods=['GET', 'POST'])
def login():
    # 如果已經登入，直接導回首頁
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = LoginForm()
    # 如果表單驗證通過 (POST 請求且資料正確)
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        # 驗證使用者是否存在以及密碼是否正確
        if user is None or not check_password_hash(user.password_hash, form.password.data):
            flash('無效的用戶名或密碼 (Invalid username or password)')
            return redirect(url_for('login'))
        
        # 登入使用者
        login_user(user, remember=form.remember_me.data)
        return redirect(url_for('dashboard'))
    return render_template('login.html', form=form)

# 註冊路由
@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = RegistrationForm()
    if form.validate_on_submit():
        # 建立新使用者物件
        user = User(username=form.username.data)
        # 設定加密後的密碼
        user.password_hash = generate_password_hash(form.password.data)
        # 預設註冊的都是一般使用者，非管理員
        user.is_admin = False
        db.session.add(user)
        db.session.commit()
        flash('恭喜，您已成功註冊！現在可以登入了。')
        return redirect(url_for('login'))
    return render_template('register.html', form=form)

# 登出路由
@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('index'))

# 文章詳細頁面路由，包含留言功能
@app.route('/post/<int:post_id>', methods=['GET', 'POST'])
def post_detail(post_id):
    # 取得文章，若不存在則回傳 404
    post = Post.query.get_or_404(post_id)
    form = CommentForm()
    
    # 處理新留言提交
    if form.validate_on_submit():
        comment = Comment(content=form.content.data, author_name=form.author_name.data, post=post)
        db.session.add(comment)
        db.session.commit()
        flash('您的留言已發布！ (Your comment has been published!)')
        return redirect(url_for('post_detail', post_id=post.id))
    return render_template('post.html', post=post, form=form)

# 後台管理頁面 (需登入)
@app.route('/dashboard')
@login_required
def dashboard():
    posts = Post.query.order_by(Post.created_at.desc()).all()
    return render_template('dashboard.html', posts=posts)

# 新增文章路由 (需登入)
@app.route('/post/new', methods=['GET', 'POST'])
@login_required
def new_post():
    form = PostForm()
    if form.validate_on_submit():
        post = Post(title=form.title.data, content=form.content.data, 
                    summary=form.summary.data, category=form.category.data)
        db.session.add(post)
        db.session.commit()
        flash('文章已建立！ (Post created!)')
        return redirect(url_for('index'))
    return render_template('edit_post.html', title='新增文章', form=form)

# 編輯文章路由 (需登入)
@app.route('/post/<int:post_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_post(post_id):
    post = Post.query.get_or_404(post_id)
    form = PostForm()
    if form.validate_on_submit():
        # 更新文章內容
        post.title = form.title.data
        post.content = form.content.data
        post.summary = form.summary.data
        post.category = form.category.data
        db.session.commit()
        flash('文章已更新！ (Post updated!)')
        return redirect(url_for('post_detail', post_id=post.id))
    elif request.method == 'GET':
        # 載入現有資料到表單
        form.title.data = post.title
        form.content.data = post.content
        form.summary.data = post.summary
        form.category.data = post.category
    return render_template('edit_post.html', title='編輯文章', form=form)

# 刪除文章路由 (需登入，限 POST 請求避免誤觸)
@app.route('/post/<int:post_id>/delete', methods=['POST'])
@login_required
def delete_post(post_id):
    post = Post.query.get_or_404(post_id)
    db.session.delete(post)
    db.session.commit()
    flash('文章已刪除！ (Post deleted!)')
    return redirect(url_for('dashboard'))

# 搜尋路由
@app.route('/search')
def search():
    q = request.args.get('q')
    if q:
        # 搜尋標題、內容或分類中包含關鍵字的文章
        posts = Post.query.filter(or_(Post.title.contains(q), Post.content.contains(q), Post.category.contains(q))).all()
    else:
        posts = []
    return render_template('search.html', posts=posts, q=q)

# 應用程式進入點
if __name__ == '__main__':
    with app.app_context():
        # 建立資料庫表格 (如果不存在)
        db.create_all()
        # 檢查是否已存在 admin 使用者，若無則建立
        if not User.query.filter_by(username='admin').first():
            # 建立預設管理員帳號 'admin'，密碼 'admin'
            # 在正式環境中，請務必使用更安全的密碼！
            admin = User(username='admin', is_admin=True)
            admin.password_hash = generate_password_hash('admin') 
            db.session.add(admin)
            db.session.commit()
            print("Admin user created.")
    # 啟動開發伺服器
    app.run(debug=True)
