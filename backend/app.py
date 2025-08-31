from flask import Flask
from flask_cors import CORS
from models import db
from routes import routes
import os

app = Flask(__name__)
CORS(app)

# --- MySQL Database Config ---
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+mysqlconnector://root:root@localhost/invoice_db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Initialize SQLAlchemy with app
db.init_app(app)

# Register routes
app.register_blueprint(routes)

# Create tables inside app context
with app.app_context():
    db.create_all()  # Now it knows the app

# Optional root route
@app.route("/")
def home():
    return "Invoice Generator API is running!"

if __name__ == "__main__":
    app.run(debug=True)
