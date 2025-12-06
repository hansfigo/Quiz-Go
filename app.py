import os
from flask import Flask, render_template, redirect, url_for, request, flash, jsonify, session
from flask_login import login_required, logout_user, current_user
from dotenv import load_dotenv

from extensions import db, login_manager
from models import User, Question
from services.weather_service import WeatherService
from services.auth_service import AuthService
from services.quiz_service import QuizService
from services.user_service import UserService

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev')

database_url = os.getenv('DATABASE_URL')
if database_url:
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url.replace('postgres://', 'postgresql://')
else:
    base_dir = os.path.abspath(os.path.dirname(__file__))
    db_path = os.path.join(base_dir, 'instance', 'quiz.db')
    os.makedirs(os.path.join(base_dir, 'instance'), exist_ok=True)
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
login_manager.init_app(app)

weather_service = WeatherService()
auth_service = AuthService()
quiz_service = QuizService()
user_service = UserService()

@login_manager.user_loader
def load_user(user_id):
    return user_service.get_user_by_id(user_id)

@app.route('/', methods=['GET', 'POST'])
def home():
    weather_data = None
    if request.method == 'POST':
        city = request.form.get('city')
        weather_data = weather_service.get_weather(city)
        if not weather_data:
            flash('Maaf, kota tidak ditemukan', 'error')
    return render_template('index.html', weather=weather_data, title="Home | Quiz Go")

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        nickname = request.form['nickname']
        password = request.form['password']
        confirm = request.form['confirm']
        
        if password != confirm:
            flash('Konfirmasi password ga sesuai.', 'warning')
            return redirect(url_for('register'))
            
        success, msg = auth_service.register_user(username, nickname, password)
        if success:
            flash(msg, 'success')
            return redirect(url_for('home'))
        else:
            flash(msg, 'error')
            return redirect(url_for('register'))
            
    return render_template('auth.html', mode='register', title="Register | Quiz Go")

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if auth_service.login_by_credentials(username, password):
            flash('Berhasil Login!!', 'success')
            return redirect(url_for('home'))
            
        flash('Login gagal. cek lagi username dan password Anda.', 'error')
    return render_template('auth.html', mode='login', title="Login | Quiz Go")

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Anda telah logout.', 'info')
    return redirect(url_for('login'))

@app.route('/quiz', methods=['GET', 'POST'])
@login_required
def quiz():
    if request.method == 'POST':
        q_id = request.form.get('question_id')
        answer = request.form.get('answer')
        
        if quiz_service.submit_answer(current_user, q_id, answer):
            flash('Benar!! +10 Poin.', 'success')
        else:
            flash('Hahaa Salah :(', 'error')
        return redirect(url_for('quiz'))
        
    last_id = session.get('last_q_id')
    question = quiz_service.get_random_question(exclude_id=last_id)
    
    if not question:
        flash('Lum ada soal', 'warning')
        return redirect(url_for('home'))
        
    session['last_q_id'] = question['id']
    return render_template('quiz.html', q=question, title="Quiz | Quiz Go")

@app.route('/leaderboard')
@login_required
def leaderboard():
    users = quiz_service.get_leaderboard_data()
    return render_template('leaderboard.html', users=users, title="Leaderboard | Quiz Go")

@app.route('/api/leaderboard')
def api_leaderboard():
    users = quiz_service.get_leaderboard_data()
    data = [{'nickname': u.nickname, 'score': u.score} for u in users]
    return jsonify(data)

@app.cli.command("init-db")
def init_db():
    db.create_all()
    if Question.query.count() == 0:
        qs = [
            Question(text="Apa itu Computer Vision?", choice1="Teknologi proyeksi visual", choice2="Bidang AI untuk pemahaman visual", choice3="Visualisasi data statistik", choice4="Sistem operasi berbasis grafis", correct_answer="Bidang AI untuk pemahaman visual"),
            Question(text="Framework Python untuk AI?", choice1="Laravel", choice2="TensorFlow", choice3="React", choice4="Vue", correct_answer="TensorFlow"),
            Question(text="Model AI populer?", choice1="GPT", choice2="JPG", choice3="PNG", choice4="PPT", correct_answer="GPT"),
            Question(text="Apa itu NLP?", choice1="Natural Language Processor", choice2="Natural Language Processing", choice3="Natural Learning Protocol", choice4="Neural Language Program", correct_answer="Natural Language Processing"),
            Question(text="Library python buat data table?", choice1="Pandas", choice2="Koala", choice3="Dbeaver", choice4="Catty", correct_answer="Pandas")
        ]
        db.session.bulk_save_objects(qs)
        db.session.commit()
    print("Database inited")

if __name__ == '__main__':
    app.run(debug=True)
