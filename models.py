from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AdminCredentials(Base):
    __tablename__ = "admin_credentials"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    admin_id_code = Column(String)
    security_key_hash = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class AiResponses(Base):
    __tablename__ = "ai_responses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    keywords = Column(String)
    response_text = Column(String)
    category = Column(String)
    updated_by = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class BmiRecords(Base):
    __tablename__ = "bmi_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String, nullable=True)
    age = Column(Integer)
    gender = Column(String)
    height_cm = Column(Float)
    weight_kg = Column(Float)
    bmi_score = Column(Float)
    category = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CosmicGuideItems(Base):
    __tablename__ = "cosmic_guide_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    bmi_category = Column(String)
    guide_type = Column(String)
    title = Column(String)
    description = Column(String)
    image_url = Column(String, nullable=True)
    reps_or_duration = Column(String, nullable=True)
    benefits = Column(String, nullable=True)
    display_order = Column(Integer)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MotivationalQuotes(Base):
    __tablename__ = "motivational_quotes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    quote_text = Column(String)
    author = Column(String, nullable=True)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class NotificationBroadcasts(Base):
    __tablename__ = "notification_broadcasts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String)
    message = Column(String)
    sent_by = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Notifications(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    title = Column(String)
    message = Column(String)
    is_read = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    full_name = Column(String)
    username = Column(String)
    gender = Column(String, nullable=True)
    date_of_birth = Column(String, nullable=True)
    mobile_number = Column(String, nullable=True)
    bio = Column(String, nullable=True)
    avatar_url = Column(String, nullable=True)
    role = Column(String)
    theme = Column(String)
    remember_me = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserNotificationReads(Base):
    __tablename__ = "user_notification_reads"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    broadcast_id = Column(Integer)
    is_read = Column(Integer)
    read_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


