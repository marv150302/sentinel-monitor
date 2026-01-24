from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Dict, Any

class ServiceBase(BaseModel):

    name: str = Field(..., min_length=1, max_length=100)
    service_type: Optional[str] = Field(None, max_length=50)
    host: Optional[str] = Field(None, max_length=200)
    port: Optional[str] = Field(None, ge=1, le=65535)

class ServiceCreate(ServiceBase):
    pass

class ServiceUpdate(BaseModel):
    status: Optional[str] = None
    last_seen: Optional[datetime] = None

class ServiceInDB(ServiceBase):
    id: int
    status: str
    last_seen: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class MetricBase(BaseModel):
    service_id: int
    metric_name: str = Field(...,max_length=100)
    metric_value: float
    tags: Optional[Dict[str, Any]] = None


class MetricCreate(MetricBase):
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class MetricInDB(MetricBase):
    id: int
    timestamp: datetime

    class Config:
        from_attributes = True

#alert schemas

class AlertBase(BaseModel):
    service_id: int
    alert_type: str = Field(...,max_length=50)
    severity: str = Field(...,max_length=20)
    message: str = Field(...,max_length=500)
    value: Optional[float] = None
    threshold: Optional[float] = None

class AlertCreate(AlertBase):
    pass

class AlertUpdate(BaseModel):
    resolved: Optional[bool] = None
    resolved_at: Optional[datetime] = None

class AlertInDB(AlertBase):
    id: int
    timestamp: datetime
    resolved: bool
    resolved_at: Optional[datetime]

    class Config:
        from_attributes = True

#health check schema
class HealthCheck(BaseModel):
    status: str
    database: bool
    redis: Optional[bool] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)