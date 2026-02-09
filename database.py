

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-57974a40a01e4272b56d8cc87f5aa3a2-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NzA2NDYyMDQsInAiOnsicm9hIjp7Im5zIjpbIjU5NjFlYTJiLWE0OTMtNDZmMy1hYjc4LTdhYWRiZDc4NzEzNiJdfSwicnciOnsibnMiOlsiNTk2MWVhMmItYTQ5My00NmYzLWFiNzgtN2FhZGJkNzg3MTM2Il19fSwicmlkIjoiNGViNWU3OGMtMzNhMy00ZGVjLWJhZWQtNDYxY2NmOGM2ZjNhIn0.aQZDwmjWDT0OUenNMl8Usy69hXNSK2BIIQQXsrApLxZbYeuUW-okUGMMLnpx_yG_Gk7sx2dZBOG1PLslsLPOAg",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

