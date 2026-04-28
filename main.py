from db import engine, Base
import models  #  VERY IMPORTANT

print("Creating tables...")

Base.metadata.create_all(bind=engine)

print("Tables created successfully!")