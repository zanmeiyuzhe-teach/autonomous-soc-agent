"""SQLAlchemy持久化模型"""
from app.extensions import db
from datetime import datetime, timezone


class AlertRecord(db.Model):
    """告警记录"""
    __tablename__ = "alert_records"
    id = db.Column(db.Integer, primary_key=True)
    alert_id = db.Column(db.String(50), unique=True, nullable=False)
    timestamp = db.Column(db.String(50))
    source_host = db.Column(db.String(100))
    source_ip = db.Column(db.String(50))
    alert_type = db.Column(db.String(200))
    severity = db.Column(db.String(20))
    description = db.Column(db.Text)
    raw_log = db.Column(db.Text)
    classification = db.Column(db.String(50))
    triage_confidence = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class PipelineRunRecord(db.Model):
    """流水线执行记录"""
    __tablename__ = "pipeline_runs"
    id = db.Column(db.Integer, primary_key=True)
    run_id = db.Column(db.String(100), unique=True, nullable=False)
    alert_id = db.Column(db.String(50), nullable=False)
    state = db.Column(db.String(30))
    pipeline_type = db.Column(db.String(50))
    requires_approval = db.Column(db.Boolean, default=True)
    execution_time_ms = db.Column(db.Integer)
    error_message = db.Column(db.Text)
    started_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    completed_at = db.Column(db.DateTime)


class AgentLogRecord(db.Model):
    """Agent执行日志"""
    __tablename__ = "agent_logs"
    id = db.Column(db.Integer, primary_key=True)
    run_id = db.Column(db.String(100))
    agent_id = db.Column(db.String(50))
    execution_time_ms = db.Column(db.Integer)
    llm_tokens_used = db.Column(db.Integer)
    status = db.Column(db.String(20))
    error_message = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))