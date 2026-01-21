"""
LLM-Based Reasoning and Explanation Generation
Uses local Ollama or HuggingFace models for explainability
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List
from pathlib import Path
import yaml
import json
from loguru import logger


class MedicalReasoner:
    """Generate medical reasoning and explanations using LLM"""
    
    def __init__(self, config_path: str = None):
        """Initialize LLM reasoner"""
        if config_path is None:
            config_path = Path(__file__).parent.parent.parent / "config" / "config.yaml"
        
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        self.llm_config = self.config['llm']
        self.provider = self.llm_config['provider']
        
        # Initialize LLM client
        self.client = self._initialize_llm()
        
        # Load prompt templates
        self.templates = self._load_prompt_templates()
    
    def _initialize_llm(self):
        """Initialize LLM client based on provider"""
        if self.provider == 'ollama':
            return self._init_ollama()
        elif self.provider == 'huggingface':
            return self._init_huggingface()
        elif self.provider == 'openai':
            return self._init_openai()
        else:
            logger.warning(f"Unknown LLM provider: {self.provider}. Using rule-based fallback.")
            return None
    
    def _init_ollama(self):
        """Initialize Ollama client"""
        try:
            import ollama
            
            # Test connection
            model_name = self.llm_config['ollama']['model']
            logger.info(f"Connecting to Ollama with model: {model_name}")
            
            return ollama
        except Exception as e:
            logger.error(f"Failed to initialize Ollama: {e}")
            logger.warning("Falling back to rule-based reasoning")
            return None
    
    def _init_huggingface(self):
        """Initialize HuggingFace client"""
        try:
            from transformers import pipeline
            
            model_name = self.llm_config['huggingface']['model']
            logger.info(f"Loading HuggingFace model: {model_name}")
            
            generator = pipeline(
                'text-generation',
                model=model_name,
                device=self.llm_config['huggingface']['device']
            )
            
            return generator
        except Exception as e:
            logger.error(f"Failed to initialize HuggingFace: {e}")
            logger.warning("Falling back to rule-based reasoning")
            return None
    
    def _init_openai(self):
        """Initialize OpenAI client (fallback option)"""
        try:
            import openai
            import os
            
            openai.api_key = os.getenv('OPENAI_API_KEY')
            logger.info("OpenAI client initialized")
            return openai
        except Exception as e:
            logger.error(f"Failed to initialize OpenAI: {e}")
            return None
    
    def _load_prompt_templates(self) -> Dict[str, str]:
        """Load or create prompt templates"""
        return {
            'medical_reasoning': """You are an emergency medical triage expert. Analyze the following patient data and provide medical reasoning for their prioritization.

Patient Data:
- Injury Severity: {injury_severity}
- Consciousness Level: {consciousness_level}
- Mobility: {mobility}
- Bleeding: {bleeding}
- Age: {age}
- Infection Risk: {infection_risk}

Environmental Factors:
- Terrain Accessibility: {terrain}
- Evacuation Time: {evacuation_time} minutes
- Medical Supply Stress: {supply_stress}
- Staff Availability: {staff_availability}

Priority Assigned: {priority_level}
Urgency Score: {urgency_score:.2f}/1.0

Provide a concise medical reasoning (3-4 sentences) explaining WHY this patient was given this priority level. Focus on the most critical factors.""",
            
            'factor_explanation': """Based on the patient's condition and environment, identify the PRIMARY risk factor and explain its impact.

Top Contributing Factors:
{factor_list}

Explain in 2-3 sentences which factor is most critical and why.""",
            
            'recommended_action': """Given this patient's priority level ({priority_level}) and condition, recommend immediate medical actions.

Patient Summary:
{patient_summary}

Provide 2-3 specific, actionable recommendations for medical staff."""
        }
    
    def generate_medical_reasoning(
        self, 
        patient_data: Dict[str, Any],
        priority_level: str,
        urgency_score: float,
        environmental_data: Dict[str, Any]
    ) -> str:
        """
        Generate medical reasoning for prioritization decision
        
        Args:
            patient_data: Patient medical information
            priority_level: Assigned priority (CRITICAL, URGENT, etc.)
            urgency_score: Calculated urgency score
            environmental_data: Environmental constraints
            
        Returns:
            Medical reasoning text
        """
        # Prepare prompt
        prompt = self.templates['medical_reasoning'].format(
            injury_severity=patient_data.get('injury_severity', 'Unknown'),
            consciousness_level=patient_data.get('consciousness_level', 'Unknown'),
            mobility=patient_data.get('mobility', 'Unknown'),
            bleeding=patient_data.get('bleeding_severity', 'None'),
            age=patient_data.get('age', 'Unknown'),
            infection_risk=patient_data.get('infection_risk', 'Low'),
            terrain=environmental_data.get('terrain_accessibility', 'Unknown'),
            evacuation_time=environmental_data.get('evacuation_time_minutes', 'Unknown'),
            supply_stress=environmental_data.get('supply_stress_ratio', 0.5),
            staff_availability=environmental_data.get('staff_availability_ratio', 0.5),
            priority_level=priority_level,
            urgency_score=urgency_score
        )
        
        # Generate reasoning
        if self.client is not None:
            reasoning = self._call_llm(prompt)
        else:
            # Fallback to rule-based
            reasoning = self._rule_based_reasoning(
                patient_data, priority_level, urgency_score, environmental_data
            )
        
        return reasoning
    
    def explain_contributing_factors(
        self, 
        contributions: Dict[str, Any]
    ) -> str:
        """
        Explain which factors contributed most to the decision
        
        Args:
            contributions: Dictionary of feature contributions
            
        Returns:
            Factor explanation text
        """
        # Format factor list
        factor_list = "\n".join([
            f"- {feature}: {data['value']:.2f} (importance: {data['importance']:.2f})"
            for feature, data in contributions.items()
        ])
        
        prompt = self.templates['factor_explanation'].format(
            factor_list=factor_list
        )
        
        if self.client is not None:
            explanation = self._call_llm(prompt)
        else:
            # Fallback
            top_factor = max(contributions.items(), key=lambda x: x[1]['contribution'])
            explanation = f"The primary risk factor is {top_factor[0]} with a value of {top_factor[1]['value']:.2f}. This significantly impacts the patient's prioritization due to its high importance in medical triage."
        
        return explanation
    
    def recommend_actions(
        self, 
        patient_data: Dict[str, Any],
        priority_level: str
    ) -> List[str]:
        """
        Recommend medical actions based on priority
        
        Args:
            patient_data: Patient information
            priority_level: Assigned priority
            
        Returns:
            List of recommended actions
        """
        patient_summary = json.dumps(patient_data, indent=2)
        
        prompt = self.templates['recommended_action'].format(
            priority_level=priority_level,
            patient_summary=patient_summary
        )
        
        if self.client is not None:
            actions_text = self._call_llm(prompt)
            actions = [a.strip() for a in actions_text.split('\n') if a.strip()]
        else:
            # Fallback to rule-based
            actions = self._rule_based_actions(patient_data, priority_level)
        
        return actions[:3]  # Return top 3 actions
    
    def _call_llm(self, prompt: str) -> str:
        """Call LLM with prompt"""
        try:
            if self.provider == 'ollama':
                response = self.client.generate(
                    model=self.llm_config['ollama']['model'],
                    prompt=prompt,
                    options={
                        'temperature': self.llm_config['ollama']['temperature'],
                        'num_predict': self.llm_config['ollama']['max_tokens']
                    }
                )
                return response['response'].strip()
            
            elif self.provider == 'huggingface':
                response = self.client(
                    prompt,
                    max_new_tokens=self.llm_config['huggingface']['max_new_tokens'],
                    temperature=self.llm_config['huggingface']['temperature'],
                    do_sample=True
                )
                return response[0]['generated_text'].replace(prompt, '').strip()
            
            elif self.provider == 'openai':
                response = self.client.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.3,
                    max_tokens=500
                )
                return response.choices[0].message.content.strip()
        
        except Exception as e:
            logger.error(f"LLM call failed: {e}")
            return self._rule_based_fallback(prompt)
    
    def _rule_based_reasoning(
        self, 
        patient_data: Dict[str, Any],
        priority_level: str,
        urgency_score: float,
        environmental_data: Dict[str, Any]
    ) -> str:
        """Rule-based fallback for reasoning generation"""
        
        injury = patient_data.get('injury_severity', 'Unknown')
        consciousness = patient_data.get('consciousness_level', 'Unknown')
        
        if priority_level == 'CRITICAL':
            return (
                f"This patient is classified as CRITICAL due to {injury.lower()} injuries "
                f"and {consciousness.lower()} consciousness level. Immediate intervention is required. "
                f"Environmental constraints (evacuation time: {environmental_data.get('evacuation_time_minutes', 'unknown')} min) "
                f"further complicate rapid response. Priority evacuation and advanced medical support are essential."
            )
        elif priority_level == 'URGENT':
            return (
                f"This patient requires urgent attention with {injury.lower()} injuries. "
                f"While not immediately life-threatening, delayed treatment could worsen outcomes. "
                f"Resource availability and terrain accessibility should be considered for timely evacuation."
            )
        elif priority_level == 'MODERATE':
            return (
                f"This patient has {injury.lower()} injuries requiring medical attention but is stable. "
                f"Standard medical protocols apply with monitoring for deterioration. "
                f"Can be treated after critical and urgent cases are stabilized."
            )
        else:
            return (
                f"This patient is stable with {injury.lower()} injuries. "
                f"Routine medical care is sufficient with regular monitoring. "
                f"Low priority for evacuation unless condition changes."
            )
    
    def _rule_based_actions(
        self, 
        patient_data: Dict[str, Any],
        priority_level: str
    ) -> List[str]:
        """Rule-based action recommendations"""
        
        actions = []
        
        if priority_level == 'CRITICAL':
            actions.extend([
                "Immediate airway, breathing, circulation (ABC) assessment",
                "Prepare for emergency evacuation with advanced life support",
                "Administer critical interventions (bleeding control, oxygen, IV access)"
            ])
        elif priority_level == 'URGENT':
            actions.extend([
                "Stabilize vital signs and reassess every 15 minutes",
                "Arrange evacuation within next 2-4 hours",
                "Administer pain management and wound care"
            ])
        elif priority_level == 'MODERATE':
            actions.extend([
                "Provide standard wound care and pain relief",
                "Monitor for deterioration every hour",
                "Schedule evacuation when resources available"
            ])
        else:
            actions.extend([
                "Basic first aid and comfort measures",
                "Regular monitoring every 4 hours",
                "Can self-evacuate or wait for scheduled transport"
            ])
        
        return actions
    
    def _rule_based_fallback(self, prompt: str) -> str:
        """Generic fallback response"""
        return "Medical assessment based on standard triage protocols. Detailed reasoning requires clinical judgment and consideration of all available patient data."
