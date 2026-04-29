import os
from flask import Flask

def create_app():
    app = Flask(__name__,
                static_folder='static',
                template_folder='templates')
    
    app.config.from_mapping(
        SECRET_KEY=os.environ.get('SECRET_KEY') or 'dev-secret-key',
        DATA_DIR=os.path.join(os.path.dirname(os.path.dirname(__file__))),
        UPLOAD_FOLDER=os.path.join(os.path.dirname(os.path.dirname(__file__)), 'uploads')
    )
    
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    from .routes import main
    app.register_blueprint(main.bp)
    
    return app
