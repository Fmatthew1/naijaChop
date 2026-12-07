from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Replace user, password, and database name with your own
DATABASE_URL = "mysql+pymysql://root:your_password@localhost:3306/your_database"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()