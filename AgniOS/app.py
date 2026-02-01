from agnios import create_app
from agnios.extensions import db

app = create_app()

if __name__ == '__main__':
    with app.app_context():
        # db.create_all() # redundant if init_db handles it, but safe to keep or remove
        # Use init_db.py for DB creation usually, but for simple app, keeping it here is fine.
        # But wait, create_app creates files.
        pass
    print("Starting AgniOS...")
    app.run(debug=True, port=5000)
