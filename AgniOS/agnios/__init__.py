from flask import Flask
from flask_cors import CORS
from .extensions import db, jwt
from .config import Config

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    CORS(app)
    db.init_app(app)
    jwt.init_app(app)

    # Register Blueprints
    from .routes.auth import auth_bp
    from .routes.meals import meals_bp
    from .routes.analysis import analysis_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/user')
    app.register_blueprint(meals_bp, url_prefix='/api')
    app.register_blueprint(analysis_bp, url_prefix='/api')

    @app.route('/')
    def index():
        return "AGNI OS Backend is running. Please visit the Frontend at <a href='http://localhost:5173'>http://localhost:5173</a>"

    return app
