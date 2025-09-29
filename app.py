from flask import Flask, redirect, url_for
from flask_scss import Scss
from extensions import db, migrate, login_manager
from routes import register_route
from models import User
from flask_bcrypt import Bcrypt


def create_app():
    app = Flask(__name__, template_folder='templates', static_folder='static')
    Scss(app)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
    app.secret_key = 'SOME KEY'
    app.config['DEBUG'] = True

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(id):
        return User.query.get(id)

    @login_manager.unauthorized_handler
    def unauthorized_callback():
        return redirect(url_for('index'))

    bcrypt = Bcrypt(app)
    register_route(app, db, bcrypt)

    return app
