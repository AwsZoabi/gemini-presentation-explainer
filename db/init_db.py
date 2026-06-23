from db.database import Base, engine
from db import models


def init_db():
    Base.metadata.create_all(bind=engine)
    print("Database created successfully.")


if __name__ == "__main__":
    init_db()