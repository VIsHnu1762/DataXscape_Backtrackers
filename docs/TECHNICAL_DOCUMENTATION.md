# 🏥 MEDTRIAGE AI - Technical Documentation

## System Architecture Deep Dive

### Overview

MEDTRIAGE AI is a production-grade emergency medical prioritization system that combines traditional machine learning with modern LLM-based reasoning to deliver explainable, medically sound triage decisions.

---

## 🏗️ Architecture Components

### 1. Data Ingestion Layer

**Purpose**: Load and validate raw medical and environmental datasets

**Components**:
- CSV/Excel parsers with schema validation
- Data type inference and correction
- Duplicate detection and removal
- Initial quality checks

**Technologies**: Pandas, Pydantic

---

### 2. Data Processing Layer

**Purpose**: Clean, transform, and prepare data for analysis

#### A. MedicalDataCleaner (`src/data_processing/cleaner.py`)

**Key Features**:
- **Intelligent Imputation**: Uses medical logic to fill missing values
  - Age: Median by location
  - Injury Severity: Inferred from symptoms
  - Consciousness: Inferred from injury severity
  - Mobility: Inferred from consciousness + injury

- **Conflict Resolution**:
  - Unconscious + Mobile → Corrected to Immobile
  - Critical + Alert → Downgraded to Severe
  - Mild injury + Severe bleeding → Adjusted

- **Outlier Handling**:
  - Age validation (0-120 years)
  - Negative values correction
  - Statistical outlier detection (3σ threshold)

#### B. FeatureEngineer (`src/data_processing/feature_engineering.py`)

**Derived Features** (25+ features):

**Medical Features**:
1. `injury_severity_score`: Normalized 0-1 injury severity
2. `vital_signs_stability`: Combined consciousness + mobility score
3. `bleeding_score`: Bleeding severity (0-1)
4. `infection_risk_score`: Infection likelihood (0-1)
5. `age_vulnerability_score`: U-shaped curve (children & elderly)
6. `compound_injury_flag`: Multiple serious conditions
7. `mobility_constraint_index`: Movement limitation score

**Environmental Features**:
8. `terrain_accessibility_score`: Terrain difficulty (0-1)
9. `evacuation_delay_score`: Normalized evacuation time
10. `supply_stress_ratio`: Patients per supply unit
11. `staff_availability_ratio`: Patients per medical staff
12. `power_reliability_score`: Infrastructure stability
13. `communication_delay_score`: Communication latency

**Composite Features**:
14. `urgency_score`: Medical urgency (40% injury + 30% vitals + 20% bleeding + 10% infection)
15. `response_capability_index`: How hard to respond (terrain + evacuation + communication + power)
16. `resource_stress_index`: Supply-demand mismatch (60% supplies + 40% staff)
17. `terrain_penalty_score`: Urgency × terrain difficulty
18. `total_risk_score`: **PRIMARY METRIC** (50% urgency + 25% response + 25% resources)

---

### 3. Knowledge Base Layer

**Purpose**: Persistent storage with full audit trail

#### Database Schema (SQLAlchemy ORM)

**Tables**:

1. **locations**: Geographic locations/camps
   - location_id (PK)
   - location_name, latitude, longitude
   - region

2. **patients**: Patient medical records
   - patient_id (PK)
   - location_id (FK)
   - Demographics: age, gender
   - Medical: injury_severity, consciousness_level, mobility
   - Risk factors: bleeding_severity, infection_risk
   - Timestamps: admission_time, last_assessment

3. **environmental_factors**: Location constraints
   - location_id (FK)
   - Terrain: terrain_type, terrain_accessibility
   - Logistics: evacuation_time_minutes, distance_to_hospital_km
   - Infrastructure: power_availability, communication_status

4. **medical_resources**: Available resources
   - location_id (FK)
   - Staff: total_medical_staff, available_doctors, available_nurses
   - Supplies: medical_supply_units, blood_units_available
   - Capacity: bed_capacity, occupied_beds

5. **prioritization_decisions**: ML predictions
   - patient_id (FK)
   - priority_level: CRITICAL, URGENT, MODERATE, STABLE
   - urgency_score, confidence_score
   - Contributing factors breakdown
   - model_used, model_version
   - decision_time

6. **decision_explanations**: LLM-generated reasoning
   - decision_id (FK)
   - medical_reasoning: Why this priority
   - factor_breakdown: What contributed most
   - recommended_action: What to do
   - llm_model, generation_time_seconds

7. **data_quality_logs**: Audit trail
   - issue_type, field_name
   - original_value, resolved_value
   - resolution_method, confidence

8. **system_metrics**: Performance tracking
   - metric_name, metric_value
   - context (JSON)
   - recorded_at

**Relationships**:
- Location → Patients (1:N)
- Location → Environmental Factors (1:N)
- Location → Medical Resources (1:N)
- Patient → Prioritization Decisions (1:N)
- Decision → Explanation (1:1)

---

### 4. Intelligent Decision Engine

#### A. Machine Learning Component (`src/models/ml_model.py`)

**Primary Model**: XGBoost Classifier

**Configuration**:
```python
n_estimators: 200
max_depth: 8
learning_rate: 0.05
objective: multi:softmax
num_class: 4  # STABLE, MODERATE, URGENT, CRITICAL
```

**Backup Model**: Random Forest Classifier

**Training Pipeline**:
1. Feature selection (25+ features)
2. Train/test split (80/20, stratified)
3. Model training with cross-validation
4. Feature importance calculation
5. Performance evaluation (accuracy, F1, ROC-AUC)

**Output**:
- Priority predictions (0-3 numeric, mapped to labels)
- Probability distributions for each class
- Confidence scores
- Feature contributions per patient

#### B. LLM Reasoning Component (`src/reasoning/llm_reasoner.py`)

**Supported Models**:
1. **Ollama** (Local, Recommended):
   - Llama-3.2-3B (fast, efficient)
   - Mistral-7B (more detailed)
   - Phi-3 (compact)

2. **HuggingFace** (Alternative):
   - Mistral-7B-Instruct
   - Any instruction-tuned model

3. **OpenAI** (Fallback):
   - GPT-3.5-Turbo

**Prompt Engineering**:

Template 1: Medical Reasoning
```
Analyze patient with:
- Injury: {severity}
- Consciousness: {level}
- Mobility: {status}
- Environmental factors
→ Explain why CRITICAL/URGENT/etc.
```

Template 2: Factor Explanation
```
Top factors: [list]
→ Identify primary risk factor
```

Template 3: Recommended Actions
```
Priority: {level}
→ Suggest 3 immediate actions
```

**Fallback System**:
- If LLM unavailable → Rule-based reasoning
- Medically sound defaults
- No system failure on LLM error

---

### 5. Output & Analytics Layer

#### A. Export Formats

1. **Full Results CSV**: All patients, all features
2. **Critical Patients CSV**: CRITICAL + URGENT only, sorted by risk
3. **Summary Statistics JSON**: Aggregate metrics
4. **Power BI Dataset CSV**: Optimized for visualization
5. **Explanations CSV**: Medical reasoning and actions

#### B. Power BI Integration

**Pre-designed Visualizations**:
- Priority distribution (donut chart)
- Injury severity impact (stacked bar)
- Terrain accessibility analysis (column chart)
- Supply vs demand (scatter plot)
- Top 10 critical patients (table)
- Age vulnerability (area chart)
- Factor contribution (waterfall)
- Geographic heatmap (map visual)

**KPIs**:
- Total patients
- Critical count
- Average urgency score
- Locations under stress

---

## 🔄 Data Flow

```
Raw CSV Files
    ↓
[Data Loading & Validation]
    ↓
[Medical Logic Cleaning]
    ↓
[Feature Engineering] (25+ features)
    ↓
[ML Model Prediction] (XGBoost/RF)
    ↓
[LLM Explanation Generation] (Ollama/HF)
    ↓
[Database Storage] (SQLite/PostgreSQL)
    ↓
[Multi-Format Export] (CSV, JSON, Excel)
    ↓
[Power BI Visualization]
```

---

## 🚀 Deployment Guide

### Local Development

```bash
# 1. Clone repository
git clone <repo-url>
cd DataXscape_Backtrackers

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Install Ollama (for LLM reasoning)
# macOS/Linux:
curl -fsSL https://ollama.com/install.sh | sh
# Pull model:
ollama pull llama3.2:3b

# 5. Initialize database
python src/database/init_db.py

# 6. Run pipeline
python src/pipeline/run_pipeline.py \
    --medical data/raw/medical_dataset.csv \
    --environmental data/raw/environmental_dataset.csv \
    --output data/output
```

### Production Deployment

**Option 1: Docker Container**
```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "src/pipeline/run_pipeline.py"]
```

**Option 2: Cloud Functions**
- Deploy as Azure Function or AWS Lambda
- Triggered by file upload to blob storage
- Outputs to cloud database (Azure SQL, RDS)

**Option 3: Web API**
```bash
# FastAPI deployment (optional)
uvicorn src.api.main:app --host 0.0.0.0 --port 8000
```

---

## 🧪 Testing Strategy

### Unit Tests

```bash
pytest tests/unit/ -v
```

**Coverage**:
- Data cleaning logic
- Feature engineering calculations
- Model prediction accuracy
- Database operations

### Integration Tests

```bash
pytest tests/integration/ -v
```

**Scenarios**:
- End-to-end pipeline execution
- Database persistence
- Export file generation

### Performance Tests

```bash
pytest tests/performance/ -v
```

**Metrics**:
- Processing time per 1000 patients
- Memory usage
- Model inference latency

---

## 📊 Evaluation Metrics

### Model Performance

1. **Accuracy**: Overall correct classifications
2. **Precision**: Correct CRITICAL predictions / Total CRITICAL predicted
3. **Recall**: Correct CRITICAL predictions / Actual CRITICAL cases
4. **F1-Score**: Harmonic mean of precision and recall
5. **ROC-AUC**: Multi-class area under curve

### Medical Validity

1. **Critical Case Identification Rate**: % of true emergencies caught
2. **False Negative Rate**: Critical cases missed (MUST BE <5%)
3. **Over-triage Rate**: STABLE cases marked CRITICAL
4. **Explanation Quality**: Judge scoring of reasoning clarity

### System Performance

1. **Throughput**: Patients processed per second
2. **Latency**: Time from input to decision (target: <500ms per patient)
3. **Availability**: System uptime (target: 99.9%)

---

## 🔒 Security & Privacy

### Data Protection

- **PHI Compliance**: HIPAA-ready architecture
- **Anonymization**: Optional patient ID hashing
- **Encryption**: At-rest and in-transit (TLS 1.3)
- **Access Control**: Role-based permissions

### Audit Trail

- All data quality issues logged
- Every decision traceable to input
- Model version tracking
- Explanation generation timestamps

---

## 🎯 Use Cases

### 1. Disaster Response
- Mass casualty incidents
- Natural disaster triage
- Refugee camp medical prioritization

### 2. Hospital Emergency Department
- ED triage augmentation
- Surge capacity planning
- Resource allocation optimization

### 3. Remote Medical Camps
- Military field hospitals
- Humanitarian missions
- Rural health outposts

### 4. Telemedicine
- Remote triage support
- Expert system for rural clinics
- Decision support for non-specialists

---

## 🔧 Customization Guide

### Adding New Features

```python
# In src/data_processing/feature_engineering.py
def _create_custom_feature(self, df):
    df['my_new_feature'] = df['field1'] * df['field2']
    return df
```

### Changing Priority Weights

```yaml
# In config/config.yaml
prioritization:
  weights:
    injury_severity: 0.40  # Increase injury weight
    vital_signs: 0.30
    environmental_constraints: 0.15
    resource_availability: 0.15
```

### Using Different LLM

```yaml
# In config/config.yaml
llm:
  provider: "huggingface"  # Change from ollama
  huggingface:
    model: "mistralai/Mistral-7B-Instruct-v0.2"
```

### Training with Custom Data

```python
from src.models import PrioritizationModel

model = PrioritizationModel()
X, y, features = model.prepare_training_data(your_df)
metrics = model.train(X, y)
model.save_model("models/custom_model.pkl")
```

---

## 🐛 Troubleshooting

### Issue: Ollama connection failed
**Solution**: 
```bash
ollama serve  # Start Ollama server
ollama pull llama3.2:3b  # Download model
```

### Issue: Missing values in output
**Solution**: Check data quality log in database or logs/pipeline.log

### Issue: Low model accuracy
**Solution**: 
- Increase training data
- Adjust feature weights in config.yaml
- Try backup model (Random Forest)

### Issue: Slow processing
**Solution**:
- Enable parallel processing in config
- Reduce batch size
- Use GPU for LLM (if available)

---

## 📈 Future Enhancements

### Planned Features

1. **Real-time Streaming**: Process patients as they arrive
2. **Multi-language Support**: Spanish, French, Arabic explanations
3. **Image Analysis**: Integrate wound/injury image assessment
4. **Predictive Analytics**: Forecast patient deterioration
5. **Mobile App**: Field triage app for paramedics
6. **API Gateway**: REST API for external integrations

### Research Directions

1. **Reinforcement Learning**: Learn from outcome feedback
2. **Federated Learning**: Train across multiple hospitals
3. **Explainable AI**: SHAP/LIME integration
4. **Clinical Validation**: Prospective clinical trials

---

## 📚 References

### Medical Triage Standards

- START (Simple Triage and Rapid Treatment)
- JumpSTART (Pediatric Triage)
- SALT (Sort, Assess, Lifesaving Interventions, Treatment/Transport)
- WHO Emergency Triage Assessment and Treatment

### Technical Papers

- XGBoost: "XGBoost: A Scalable Tree Boosting System" (Chen & Guestrin, 2016)
- Explainability: "Why Should I Trust You?" (Ribeiro et al., 2016)
- Medical AI: "Deep Learning in Healthcare" (Esteva et al., 2019)

---

## 👥 Team & Contact

**Project**: MEDTRIAGE AI  
**Team**: DataXscape Backtrackers  
**Competition**: Round 2 – Medical Prioritization  
**Version**: 1.0.0  
**Last Updated**: January 2026

---

## 📄 License

This project is developed for the DataXscape Hackathon. All rights reserved by the team.

---

## 🙏 Acknowledgments

- Open-source ML community (scikit-learn, XGBoost)
- Ollama for local LLM inference
- Medical professionals who reviewed triage logic
- Hackathon organizers and judges
