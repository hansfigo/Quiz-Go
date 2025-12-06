import random
from extensions import db
from models import Question, User

class QuizService:
    def get_random_question(self, exclude_id=None):
        query = Question.query
        if exclude_id:
            query = query.filter(Question.id != exclude_id)
        
        candidates = query.all()
        if not candidates:
            candidates = Question.query.all()
            if not candidates:
                return None
        
        question = random.choice(candidates)
        choices = [question.choice1, question.choice2, question.choice3, question.choice4]
        random.shuffle(choices)
        
        return {
            'id': question.id,
            'text': question.text,
            'choices': choices,
            'correct_answer': question.correct_answer
        }

    def submit_answer(self, user, question_id, answer):
        question = Question.query.get(question_id)
        if question and answer == question.correct_answer:
            user.score += 10
            db.session.commit()
            return True
        return False

    def get_leaderboard_data(self):
        return User.query.order_by(User.score.desc()).limit(10).all()
