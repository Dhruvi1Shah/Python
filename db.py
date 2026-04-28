'''from sqlalchemy import create_engine
#sqlalchemy - this is the library of python trough which we can talkwith DB without writing raw sql commands
# Create_engine - it creates a connection between python and DB
from sqlalchemy.orm import declarative_base, sessionmaker
#sqlalchemy.orm - it will convert the normal code in the sql format code
#declarative_base - inherite the properties of tables
#sessionmaker - create session so we can read or modify the data

DATABASE_URL = "mysql+mysqldb://CgYp6wwq1ALbczu.root:39BBg7Ih2qW9hjB0@gateway01.ap-southeast-1.prod.aws.tidbcloud.com:4000/test?ssl_mode=VERIFY_IDENTITY&ssl_ca=C:/Users/DhruviShah/Documents/isrgrootx1.pem"

# establisha a connection with DB
# Use this DB URL
# check if DB present or not
# create a secure connection

engine = create_engine(     
    DATABASE_URL, 
    pool_pre_ping=True, 
    connect_args={ 
        "ssl":{
            "ssl" : True
        }
    }
)

SessionLocal = sessionmaker(bind=engine) # cred operation in DB
Base = declarative_base # it createa a table from the classes which er write in the Python code
'''

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "mysql+pymysql://CgYp6wwq1ALbczu.root:39BBg7Ih2qW9hjB0@gateway01.ap-southeast-1.prod.aws.tidbcloud.com:4000/test?ssl_ca=C:/Users/DhruviShah/Documents/isrgrootx1.pem"

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    connect_args={
        "ssl": {
            "ca": "C:/Users/DhruviShah/Documents/Python/AI_Career_Copilot/isrgrootx1.pem"
        }
    }
)

SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

