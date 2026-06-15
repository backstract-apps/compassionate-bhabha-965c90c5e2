

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-2d02bca5f7da4e56950327f314962732-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODE0MjEzOTQsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVjNGZkLTNlMDEtN2QzYy04MmY0LWFlMDUwY2M1ZTQ1OCJdfSwicnciOnsibnMiOlsiMDE5ZWM0ZmQtM2UwMS03ZDNjLTgyZjQtYWUwNTBjYzVlNDU4Il19fSwicmlkIjoiNDVhYTFkMzItYjdmZi00OTk1LTk4ZDEtZWIwMmUzZWE0ZTBiIn0.1OL__WoLFoLcwCN5cOmacQT3hoY2VonoWgvWH1hKVt9CrUNwDD8nyXddV5TGnDd_gR0_pJZ7fpJTTZBgSHMoDA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

