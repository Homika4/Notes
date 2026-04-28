from flask import Flask, render_template, redirect, url_for, flash, request
from werkzeug.security import generate_password_hash, check_password_hash

from models import db, User, Task
from flask_migrate import Migrate
from forms import RegisterForm, LoginForm, AddForm, EditForm
from flask_login import LoginManager, login_user, logout_user, login_required, current_user

app = Flask(__name__)
app.config["SECRET_KEY"] = "dev"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

migrate = Migrate()
migrate.init_app(app,db)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/register', methods=["GET", "POST"])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        username = form.username.data
        password = form.password.data

        existing_user = db.session.execute(db.select(User).where(User.username==username)).scalar_one_or_none()

        if existing_user:
            flash("User already exist!")
            return redirect(url_for('register'))

        new_user = User(username=username, password_hash=generate_password_hash(password))
        db.session.add(new_user)
        db.session.commit()
        flash("You registered successfully!")
        return redirect(url_for('login'))
    return render_template('register.html', form=form)

@app.route('/login', methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        username = form.username.data
        password = form.password.data

        existing_user = db.session.execute(db.select(User).where(User.username == username)).scalar_one_or_none()

        if existing_user and check_password_hash(existing_user.password_hash, password):
            flash('You just connected')
            login_user(existing_user)
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            return redirect(url_for('dashboard'))
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("You just logout!")
    return redirect(url_for('home'))

@app.route('/dashboard')
@login_required
def dashboard():

    selected_filter = request.args.get('filter')
    selected_sort = request.args.get('sort')
    if selected_filter == "done":
         all_user_task = [task for task in current_user.tasks if task.done]
    elif selected_filter == "pending":
        all_user_task = [task for task in current_user.tasks if not task.done]
    else:
        all_user_task = current_user.tasks
    if selected_sort == "status":
        all_user_task = sorted(all_user_task, key=lambda task: task.done)
    elif selected_sort == "alpha":
        all_user_task = sorted(all_user_task, key=lambda task: task.task.lower())
    elif selected_sort == "alpha_desc":
        all_user_task = sorted(all_user_task, key=lambda task: task.task.lower(), reverse=True)
    return render_template('dashboard.html',all_user_task=all_user_task, selected_sort=selected_sort, selected_filter=selected_filter)

@app.route('/add', methods=["GET","POST"])
@login_required
def add():
    form = AddForm()
    if form.validate_on_submit():
        task = form.task.data
        new_task = Task(task=task, user_id = current_user.id)
        db.session.add(new_task)
        db.session.commit()
        flash("New task added!")
        return redirect(url_for('dashboard'))
    return render_template('add.html',form=form)

@app.route('/edit', methods=["GET","POST"])
@login_required
def edit():
    form = EditForm()
    if form.validate_on_submit():
        task_id = request.args.get('id')
        task_to_edit = db.get_or_404(Task,task_id)
        if task_to_edit.user_id == current_user.id:
            new_task = form.task.data
            task_to_edit.task = new_task
            db.session.commit()
            flash("Task edited!")
        return redirect(url_for('dashboard'))
    return render_template('edit.html',form=form)

@app.route('/delete', methods=["GET"])
@login_required
def delete():
    task_id = request.args.get('id')
    task_to_delete = db.get_or_404(Task, task_id)
    if task_to_delete.user_id == current_user.id:
        db.session.delete(task_to_delete)
        db.session.commit()
        flash('Task deleted!')
    else:
        flash("deletion non authorized!")
        return redirect(url_for('dashboard'))
    return redirect(url_for('dashboard'))

@app.route('/toggle_task', methods=["GET"])
@login_required
def toggle_task():
    task_id = request.args.get('id')
    task_to_toggle = db.get_or_404(Task, task_id)
    if task_to_toggle.user_id == current_user.id:
        task_to_toggle.done = not task_to_toggle.done
        db.session.commit()
        flash("Task status has been updated!")
    return redirect(url_for('dashboard'))

if __name__ == "__main__":
    app.run(debug=True)