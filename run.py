import os

from app import create_app

app = create_app()

if __name__ == "__main__":
    ambiente = os.getenv("APP_ENV", "development")
    app.run(debug=(ambiente == "development"))