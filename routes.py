from flask import render_template, request, redirect, url_for, session, make_response, flash, jsonify
from models import Todo
from flask_login import login_user, logout_user, current_user, login_required
from models import User


def register_route(app, db, bcrypt):
    # Task Smash
    @app.route('/', methods=["POST", "GET"])
    def index():
        if request.method == "POST":
            task_content = request.form['content']
            new_task = Todo(content=task_content)
            try:
                db.session.add(new_task)
                db.session.commit()
                return redirect("/")
            except Exception as e:
                print(f"Error:{e}")
                return f'Error:{e}'
        else:
            tasks = Todo.query.order_by(Todo.date_created).all()
            return render_template('index.html', tasks=tasks)

    @app.route("/delete/<int:id>")
    def delete(id):
        task_to_delete = Todo.query.get_or_404(id)
        try:
            db.session.delete(task_to_delete)
            db.session.commit()
            return redirect("/")
        except Exception as e:
            return f"Error:{e}"

    @app.route("/update/<int:id>", methods=["GET", "POST"])
    def update(id):
        task = Todo.query.get_or_404(id)
        if request.method == "POST":
            task.content = request.form['content']
            try:
                db.session.commit()
                return redirect("/")
            except Exception as e:
                print(f"ERROR:{e}")
                return "Error"
        else:
            return render_template("update.html", task=task)

    # User Authentication Routes

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if request.method == 'GET':
            return render_template('login.html')
        elif request.method == 'POST':
            username = request.form.get('username')
            password = request.form.get('password')

            user = User.query.filter(User.username == username).first()

            if user and bcrypt.check_password_hash(user.password, password):
                flash('Successful Login!')
                login_user(user)
                return redirect(url_for('index'))
            else:
                flash('Login Failed!')
                return render_template('login.html')

    @app.route('/logout')
    def logout():
        logout_user()
        return redirect(url_for('index'))

    @app.route('/secret')
    @login_required
    def secret():
        return 'My secret message!'


# Session Cookies
# Session


    @app.route('/set_data')
    def set_data():
        session['name'] = 'Ruslan'
        session['other'] = 'Hello World'
        return render_template('session.html', message='Session data set.')

    @app.route('/get_data')
    def get_data():
        if 'name' in session.keys() and 'other' in session.keys():
            name = session['name']
            other = session['other']
            return render_template('session.html', message=f'Name: {name}, Other: {other}')
        else:
            return render_template('session.html', message='No session found.')

    @app.route('/clear_session')
    def clear_session():
        session.clear()
        # session.pop('name')
        return render_template('session.html', message='Session cleared.')

# Cookies
    @app.route('/set_cookie')
    def set_cookie():
        response = make_response(render_template(
            'cookie.html', message='Cookie set.'))
        response.set_cookie('cookie_name', 'cookie_value')
        return response

    @app.route('/get_cookie')
    def get_cookie():
        cookie_value = request.cookies.get('cookie_name')
        return render_template('cookie.html', message=f'Cookie Value: {cookie_value}')

    @app.route('/remove_cookie')
    def remove_cookie():
        response = make_response(render_template(
            'cookie.html', message='Cookie removed.'))
        response.set_cookie('cookie_name', expires=0)
        return response


# User CRUD

    @app.route('/registration', methods=['GET', 'POST'])
    def registration():
        if request.method == 'GET':
            return render_template('registration.html')
        elif request.method == 'POST':
            username = request.form.get('username')
            password = request.form.get('password')
            role = request.form.get('role')
            description = request.form.get('description')

            hashed_password = bcrypt.generate_password_hash(
                password).decode('utf-8')

            user = User(username=username, password=hashed_password,
                        role=role, description=description)

            db.session.add(user)
            db.session.commit()
            login_user(user)
            flash('User created successfully!', 'success')
            return redirect(url_for('details', id=user.id))

    @app.route('/delete_user/<int:id>', methods=['DELETE'])
    def delete_user(id):
        User.query.filter(User.id == id).delete()

        db.session.commit()

        users = User.query.all()
        flash('User deleited successfully!', 'success')
        return render_template('details.html', user=users,)

    @app.route('/details/<id>')
    def details(id):
        user = db.session.get(User, id)
        users = User.query.all()
        return render_template('details.html', user=user, users=users)

    @app.route('/details_all')
    def details_all():
        users = User.query.all()
        return render_template('details_all.html', users=users)
