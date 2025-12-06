from models import User

class UserService:
    def get_user_by_id(self, user_id):
        try:
            return User.query.get(int(user_id))
        except:
            return None
