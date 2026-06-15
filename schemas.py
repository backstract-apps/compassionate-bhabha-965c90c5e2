from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AdminCredentials(BaseModel):
    user_id: int
    admin_id_code: str
    security_key_hash: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadAdminCredentials(BaseModel):
    user_id: int
    admin_id_code: str
    security_key_hash: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class AiResponses(BaseModel):
    keywords: str
    response_text: str
    category: str
    updated_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadAiResponses(BaseModel):
    keywords: str
    response_text: str
    category: str
    updated_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class BmiRecords(BaseModel):
    user_id: int
    name: Optional[str]=None
    age: int
    gender: str
    height_cm: float
    weight_kg: float
    bmi_score: float
    category: str
    created_at_dt: Optional[Any]=None


class ReadBmiRecords(BaseModel):
    user_id: int
    name: Optional[str]=None
    age: int
    gender: str
    height_cm: float
    weight_kg: float
    bmi_score: float
    category: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CosmicGuideItems(BaseModel):
    bmi_category: str
    guide_type: str
    title: str
    description: str
    image_url: Optional[str]=None
    reps_or_duration: Optional[str]=None
    benefits: Optional[str]=None
    display_order: int
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCosmicGuideItems(BaseModel):
    bmi_category: str
    guide_type: str
    title: str
    description: str
    image_url: Optional[str]=None
    reps_or_duration: Optional[str]=None
    benefits: Optional[str]=None
    display_order: int
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MotivationalQuotes(BaseModel):
    quote_text: str
    author: Optional[str]=None
    is_active: int
    created_at_dt: Optional[Any]=None


class ReadMotivationalQuotes(BaseModel):
    quote_text: str
    author: Optional[str]=None
    is_active: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NotificationBroadcasts(BaseModel):
    title: str
    message: str
    sent_by: int
    created_at_dt: Optional[Any]=None


class ReadNotificationBroadcasts(BaseModel):
    title: str
    message: str
    sent_by: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    user_id: int
    title: str
    message: str
    is_read: int
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    user_id: int
    title: str
    message: str
    is_read: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    full_name: str
    username: str
    gender: Optional[str]=None
    date_of_birth: Optional[str]=None
    mobile_number: Optional[str]=None
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
    role: str
    theme: str
    remember_me: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    full_name: str
    username: str
    gender: Optional[str]=None
    date_of_birth: Optional[str]=None
    mobile_number: Optional[str]=None
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
    role: str
    theme: str
    remember_me: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserNotificationReads(BaseModel):
    user_id: int
    broadcast_id: int
    is_read: int
    read_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadUserNotificationReads(BaseModel):
    user_id: int
    broadcast_id: int
    is_read: int
    read_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostAdminCredentials(BaseModel):
    user_id: int = Field(...)
    admin_id_code: str = Field(..., max_length=100)
    security_key_hash: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserNotificationReads(BaseModel):
    user_id: Union[int, float] = Field(...)
    broadcast_id: Union[int, float] = Field(...)
    is_read: Union[int, float] = Field(...)
    read_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=150)
    message: str = Field(..., max_length=100)
    is_read: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotificationBroadcasts(BaseModel):
    title: str = Field(..., max_length=150)
    message: str = Field(..., max_length=100)
    sent_by: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationBroadcastsId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=150)
    message: str = Field(..., max_length=100)
    sent_by: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    full_name: str = Field(..., max_length=100)
    username: str = Field(..., max_length=50)
    gender: Optional[str]=None
    date_of_birth: Optional[str]=None
    mobile_number: Optional[str]=None
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
    role: str = Field(..., max_length=20)
    theme: str = Field(..., max_length=20)
    remember_me: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    full_name: str = Field(..., max_length=100)
    username: str = Field(..., max_length=50)
    gender: Optional[str]=None
    date_of_birth: Optional[str]=None
    mobile_number: Optional[str]=None
    bio: Optional[str]=None
    avatar_url: Optional[str]=None
    role: str = Field(..., max_length=20)
    theme: str = Field(..., max_length=20)
    remember_me: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBmiRecords(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: Optional[str]=None
    age: Union[int, float] = Field(...)
    gender: str = Field(..., max_length=10)
    height_cm: Any = Field(...)
    weight_kg: Any = Field(...)
    bmi_score: Any = Field(...)
    category: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBmiRecordsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: Optional[str]=None
    age: Union[int, float] = Field(...)
    gender: str = Field(..., max_length=10)
    height_cm: Any = Field(...)
    weight_kg: Any = Field(...)
    bmi_score: Any = Field(...)
    category: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutUserNotificationReadsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    broadcast_id: Union[int, float] = Field(...)
    is_read: Union[int, float] = Field(...)
    read_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCosmicGuideItems(BaseModel):
    bmi_category: str = Field(..., max_length=20)
    guide_type: str = Field(..., max_length=20)
    title: str = Field(..., max_length=150)
    description: str = Field(..., max_length=100)
    image_url: Optional[str]=None
    reps_or_duration: Optional[str]=None
    benefits: Optional[str]=None
    display_order: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCosmicGuideItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    bmi_category: str = Field(..., max_length=20)
    guide_type: str = Field(..., max_length=20)
    title: str = Field(..., max_length=150)
    description: str = Field(..., max_length=100)
    image_url: Optional[str]=None
    reps_or_duration: Optional[str]=None
    benefits: Optional[str]=None
    display_order: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=150)
    message: str = Field(..., max_length=100)
    is_read: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAdminCredentialsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    admin_id_code: str = Field(..., max_length=100)
    security_key_hash: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMotivationalQuotes(BaseModel):
    quote_text: str = Field(..., max_length=100)
    author: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMotivationalQuotesId(BaseModel):
    id: str = Field(..., max_length=100)
    quote_text: str = Field(..., max_length=100)
    author: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAiResponses(BaseModel):
    keywords: str = Field(..., max_length=100)
    response_text: str = Field(..., max_length=100)
    category: str = Field(..., max_length=30)
    updated_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAiResponsesId(BaseModel):
    id: str = Field(..., max_length=100)
    keywords: str = Field(..., max_length=100)
    response_text: str = Field(..., max_length=100)
    category: str = Field(..., max_length=30)
    updated_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetAdminCredentialsIdQueryParams(BaseModel):
    """Query parameter validation for get_admin_credentials_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMotivationalQuotesIdQueryParams(BaseModel):
    """Query parameter validation for get_motivational_quotes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserNotificationReadsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_notification_reads_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationBroadcastsIdQueryParams(BaseModel):
    """Query parameter validation for get_notification_broadcasts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationBroadcastsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notification_broadcasts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBmiRecordsIdQueryParams(BaseModel):
    """Query parameter validation for get_bmi_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBmiRecordsIdQueryParams(BaseModel):
    """Query parameter validation for delete_bmi_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserNotificationReadsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_notification_reads_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCosmicGuideItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_cosmic_guide_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCosmicGuideItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_cosmic_guide_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAdminCredentialsIdQueryParams(BaseModel):
    """Query parameter validation for delete_admin_credentials_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMotivationalQuotesIdQueryParams(BaseModel):
    """Query parameter validation for delete_motivational_quotes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAiResponsesIdQueryParams(BaseModel):
    """Query parameter validation for get_ai_responses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAiResponsesIdQueryParams(BaseModel):
    """Query parameter validation for delete_ai_responses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
