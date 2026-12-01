from flask import Flask, g, render_template, session
from flask_wtf.csrf import CSRFProtect
from config import Config
from database import close_db, init_db, get_db
from models.user import find_by_id
from models.complaint import CATEGORIES, STATUSES

csrf = CSRFProtect()


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    csrf.init_app(app)
    app.teardown_appcontext(close_db)

    with app.app_context():
        init_db()

    @app.before_request
    def load_user():
        g.user = find_by_id(session["user_id"]) if session.get("user_id") else None
        if session.get("user_id") and g.user is None:
            session.clear()

    @app.context_processor
    def shared_context():
        return {"current_user": g.get("user"), "categories": CATEGORIES, "statuses": STATUSES}

    from routes.auth import bp as auth_bp
    from routes.user import bp as user_bp
    from routes.complaint import bp as complaint_bp
    from routes.admin import bp as admin_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(complaint_bp)
    app.register_blueprint(admin_bp)

    @app.errorhandler(403)
    @app.errorhandler(404)
    def error_page(error):
        return render_template("error.html", code=error.code, message=error.description), error.code

    return app


if __name__ == "__main__":
    create_app().run(debug=False)
