from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user
from extensions import db
from models import User

class AuthService:
    def register_user(self, username, nickname, password):
        if User.query.filter_by(username=username).first():
            return False, "Username sudah terdaftar."
        if User.query.filter_by(nickname=nickname).first():
            return False, "Nickname sudah terdaftar."
            
        new_user = User(username=username, nickname=nickname, 
                       password_hash=generate_password_hash(password))
        db.session.add(new_user)
        db.session.commit()
        login_user(new_user)
        return True, "Register Sukses, Welcome !!"

    def login_by_credentials(self, username, password):
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return True
        return False
