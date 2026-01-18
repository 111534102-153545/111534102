from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, TextAreaField, SelectField
from wtforms.validators import ValidationError, DataRequired, Email, EqualTo, Length
from models import User

# 登入表單
class LoginForm(FlaskForm):
    username = StringField('使用者名稱', validators=[DataRequired()]) # 必填欄位
    password = PasswordField('密碼', validators=[DataRequired()]) # 必填欄位，密碼輸入遮罩
    remember_me = BooleanField('記住我') # 勾選框
    submit = SubmitField('登入') # 送出按鈕

# 註冊表單
class RegistrationForm(FlaskForm):
    # 使用者名稱：長度限制為 2-20 字元
    username = StringField('使用者名稱', validators=[DataRequired(), Length(min=2, max=20)])
    password = PasswordField('密碼', validators=[DataRequired()])
    # 確認密碼：必須與 password 欄位相同
    confirm_password = PasswordField('確認密碼', validators=[DataRequired(), EqualTo('password', message='密碼必須相符')])
    submit = SubmitField('註冊')

    # 自定義驗證：檢查使用者名稱是否已存在
    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('此使用者名稱已被使用，請選擇其他名稱。')

# 文章編輯/新增表單
class PostForm(FlaskForm):
    title = StringField('標題', validators=[DataRequired(), Length(min=1, max=140)])
    summary = TextAreaField('摘要', validators=[Length(max=300)])
    content = TextAreaField('內容', validators=[DataRequired()])
    category = StringField('分類', validators=[DataRequired()])
    submit = SubmitField('送出')

# 留言表單
class CommentForm(FlaskForm):
    author_name = StringField('顯示名稱', validators=[DataRequired(), Length(min=1, max=64)], default='訪客')
    content = TextAreaField('留言內容', validators=[DataRequired(), Length(min=1, max=500)])
    submit = SubmitField('發布留言')

# 搜尋表單
class SearchForm(FlaskForm):
    q = StringField('Search', validators=[DataRequired()])

    # 覆寫 __init__ 方法，支援 GET 請求的參數傳遞 (request.args)
    # 一般表單預設是處理 POST 請求，搜尋通常用 GET
    def __init__(self, *args, **kwargs):
        if 'formdata' not in kwargs:
            kwargs['formdata'] = request.args
        if 'csrf_enabled' not in kwargs:
            kwargs['csrf_enabled'] = False # 搜尋通常不需要 CSRF 保護
        super(SearchForm, self).__init__(*args, **kwargs)
