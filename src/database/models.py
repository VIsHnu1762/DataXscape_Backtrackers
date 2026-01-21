"""
Database Models for MEDTRIAGE AI
Relational schema for medical prioritization system
"""

from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, 
    ForeignKey, Text, JSON, Enum
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

Base = declarative_base()


class PriorityLevel(enum.Enum):
    """Patient priority levels"""
    CRITICAL = "CRITICAL"
    URGENT = "URGENT"
    MODERATE = "MODERATE"
    STABLE = "STABLE"


class Location(Base):
    """Geographic locations/camps"""
    __tablename__ = "locations"
    
    location_id = Column(String(50), primary_key=True)
    location_name = Column(String(200))
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    region = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    patients = relationship("Patient", back_populates="location")
    environmental_factors = relationship("EnvironmentalFactor", back_populates="location")
    medical_resources = relationship("MedicalResource", back_populates="location")


class Patient(Base):
    """Patient medical data"""
    __tablename__ = "patients"
    
    patient_id = Column(String(50), primary_key=True)
    location_id = Column(String(50), ForeignKey("locations.location_id"))
    
    # Demographics
    age = Column(Integer)
    gender = Column(String(10), nullable=True)
    
    # Medical Status
    injury_severity = Column(String(20))  # Mild, Moderate, Severe, Critical
    primary_symptoms = Column(Text, nullable=True)
    secondary_symptoms = Column(Text, nullable=True)
    
    # Vital Signs
    consciousness_level = Column(String(20))  # Alert, Drowsy, Unconscious
    mobility = Column(String(20))  # Mobile, Limited, Immobile
    bleeding_severity = Column(String(20), nullable=True)  # None, Minor, Major, Severe
    
    # Risk Factors
    infection_risk = Column(String(20), nullable=True)  # Low, Medium, High
    chronic_conditions = Column(Text, nullable=True)
    special_conditions = Column(Text, nullable=True)  # Pregnancy, etc.
    
    # Timestamps
    admission_time = Column(DateTime, nullable=True)
    last_assessment = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    location = relationship("Location", back_populates="patients")
    decisions = relationship("PrioritizationDecision", back_populates="patient")


class EnvironmentalFactor(Base):
    """Environmental constraints per location"""
    __tablename__ = "environmental_factors"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    location_id = Column(String(50), ForeignKey("locations.location_id"))
    
    # Terrain & Access
    terrain_type = Column(String(50))  # Urban, Rural, Mountain, etc.
    terrain_accessibility = Column(String(20))  # Easy, Moderate, Difficult, Inaccessible
    road_quality = Column(String(20), nullable=True)
    
    # Logistics
    evacuation_time_minutes = Column(Integer)
    distance_to_hospital_km = Column(Float, nullable=True)
    
    # Infrastructure
    power_availability = Column(String(20))  # Stable, Intermittent, None
    communication_status = Column(String(20))  # Good, Poor, None
    communication_delay_seconds = Column(Integer, nullable=True)
    
    # Weather (if applicable)
    weather_condition = Column(String(50), nullable=True)
    weather_severity = Column(String(20), nullable=True)
    
    # Timestamps
    assessed_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    location = relationship("Location", back_populates="environmental_factors")


class MedicalResource(Base):
    """Medical resources available at each location"""
    __tablename__ = "medical_resources"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    location_id = Column(String(50), ForeignKey("locations.location_id"))
    
    # Staff
    total_medical_staff = Column(Integer)
    available_doctors = Column(Integer, nullable=True)
    available_nurses = Column(Integer, nullable=True)
    available_paramedics = Column(Integer, nullable=True)
    
    # Supplies
    medical_supply_units = Column(Integer)
    blood_units_available = Column(Integer, nullable=True)
    oxygen_availability = Column(String(20), nullable=True)
    equipment_status = Column(String(20), nullable=True)  # Adequate, Limited, Critical
    
    # Capacity
    bed_capacity = Column(Integer, nullable=True)
    occupied_beds = Column(Integer, nullable=True)
    isolation_capacity = Column(Integer, nullable=True)
    
    # Timestamps
    assessed_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    location = relationship("Location", back_populates="medical_resources")


class PrioritizationDecision(Base):
    """AI-generated prioritization decisions"""
    __tablename__ = "prioritization_decisions"
    
    decision_id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(String(50), ForeignKey("patients.patient_id"))
    
    # Priority Assessment
    priority_level = Column(Enum(PriorityLevel))
    urgency_score = Column(Float)  # 0-1 composite risk score
    confidence_score = Column(Float)  # Model confidence
    
    # Contributing Factors (0-1 scores)
    injury_severity_score = Column(Float)
    vital_signs_score = Column(Float)
    environmental_constraint_score = Column(Float)
    resource_availability_score = Column(Float)
    
    # Derived Metrics
    response_capability_index = Column(Float, nullable=True)
    resource_stress_index = Column(Float, nullable=True)
    terrain_penalty_score = Column(Float, nullable=True)
    
    # Model Information
    model_used = Column(String(50))
    model_version = Column(String(20), nullable=True)
    
    # Reasoning
    primary_risk_reason = Column(Text)
    secondary_factors = Column(JSON, nullable=True)
    
    # Timestamps
    decision_time = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    patient = relationship("Patient", back_populates="decisions")
    explanation = relationship("DecisionExplanation", back_populates="decision", uselist=False)


class DecisionExplanation(Base):
    """LLM-generated explanations for decisions"""
    __tablename__ = "decision_explanations"
    
    explanation_id = Column(Integer, primary_key=True, autoincrement=True)
    decision_id = Column(Integer, ForeignKey("prioritization_decisions.decision_id"))
    
    # Explanation Content
    medical_reasoning = Column(Text)  # Why this priority level
    factor_breakdown = Column(Text)  # What contributed most
    recommended_action = Column(Text)  # What should be done
    alternative_scenarios = Column(Text, nullable=True)  # What-if analysis
    
    # LLM Information
    llm_model = Column(String(50))
    llm_temperature = Column(Float, nullable=True)
    generation_time_seconds = Column(Float, nullable=True)
    
    # Timestamps
    generated_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    decision = relationship("PrioritizationDecision", back_populates="explanation")


class DataQualityLog(Base):
    """Track data quality issues and resolutions"""
    __tablename__ = "data_quality_logs"
    
    log_id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id = Column(String(50), nullable=True)
    location_id = Column(String(50), nullable=True)
    
    issue_type = Column(String(50))  # missing_value, conflict, outlier, etc.
    field_name = Column(String(100))
    original_value = Column(String(500), nullable=True)
    resolved_value = Column(String(500), nullable=True)
    resolution_method = Column(String(100))
    confidence = Column(Float, nullable=True)
    
    logged_at = Column(DateTime, default=datetime.utcnow)


class SystemMetrics(Base):
    """System performance and usage metrics"""
    __tablename__ = "system_metrics"
    
    metric_id = Column(Integer, primary_key=True, autoincrement=True)
    
    metric_name = Column(String(100))
    metric_value = Column(Float)
    metric_unit = Column(String(50), nullable=True)
    
    context = Column(JSON, nullable=True)  # Additional metadata
    
    recorded_at = Column(DateTime, default=datetime.utcnow)
