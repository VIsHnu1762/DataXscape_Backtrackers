# 🏥 MEDTRIAGE AI - Emergency Medical Prioritization System

**Round 2 – Medical Prioritization | DataXscape Hacktrackers**

## 🎯 System Overview

MEDTRIAGE AI is an intelligent decision-support system that combines structured medical and environmental data with explainable AI to prioritize emergency medical responses in resource-constrained disaster scenarios.

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    DATA INGESTION LAYER                         │
│  ┌──────────────────┐      ┌──────────────────┐               │
│  │ Medical Dataset  │      │ Environmental    │               │
│  │ (Patients)       │      │ Dataset (Camps)  │               │
│  └────────┬─────────┘      └────────┬─────────┘               │
└───────────┼──────────────────────────┼──────────────────────────┘
            │                          │
            └──────────┬───────────────┘
                       ▼
┌─────────────────────────────────────────────────────────────────┐
│              DATA PROCESSING & VALIDATION LAYER                 │
│  • Intelligent Missing Value Imputation                         │
│  • Conflict Resolution with Medical Logic                       │
│  • Data Quality Scoring                                         │
│  • Feature Engineering Pipeline                                 │
└────────────────────────────┬────────────────────────────────────┘
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    KNOWLEDGE BASE LAYER                         │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ PostgreSQL/SQLite Relational Database                   │   │
│  │  • patients                                              │   │
│  │  • locations                                             │   │
│  │  • environmental_factors                                 │   │
│  │  • medical_resources                                     │   │
│  │  • prioritization_decisions                              │   │
│  │  • decision_explanations                                 │   │
│  └─────────────────────────────────────────────────────────┘   │
└────────────────────────────┬────────────────────────────────────┘
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│               INTELLIGENT DECISION ENGINE                       │
│                                                                  │
│  ┌──────────────────────┐    ┌──────────────────────┐          │
│  │  ML Prediction       │    │  LLM Reasoning       │          │
│  │  Component           │    │  Component           │          │
│  │                      │    │                      │          │
│  │  • XGBoost           │◄──►│  • Llama/Mistral    │          │
│  │  • Random Forest     │    │  • Medical Context  │          │
│  │  • Feature Scoring   │    │  • Explanation Gen  │          │
│  └──────────┬───────────┘    └──────────┬───────────┘          │
│             │                           │                       │
│             └────────────┬──────────────┘                       │
│                          ▼                                      │
│            ┌──────────────────────────┐                         │
│            │  Risk Aggregation &      │                         │
│            │  Priority Calculation    │                         │
│            └──────────────────────────┘                         │
└────────────────────────────┬────────────────────────────────────┘
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                   OUTPUT & ANALYTICS LAYER                      │
│                                                                  │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────┐ │
│  │ JSON/CSV Export  │  │ Power BI Ready   │  │ REST API     │ │
│  │ for Analysis     │  │ Datasets         │  │ Endpoints    │ │
│  └──────────────────┘  └──────────────────┘  └──────────────┘ │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │           Interactive Dashboard (Optional)                │  │
│  │  • Critical Patient Map                                   │  │
│  │  • Supply vs Demand Analysis                              │  │
│  │  • Terrain Impact Visualization                           │  │
│  │  • Factor Contribution Charts                             │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

## 📊 Data Flow

```
Raw Data → Validation → Imputation → Feature Engineering → 
→ ML Scoring → LLM Reasoning → Priority Assignment → 
→ Explanation Generation → Visual Analytics
```

## 🧠 Core Components

### 1. Data Processing Engine
- **Intelligent Imputation**: Medical logic-based filling
- **Conflict Resolution**: Rule-based medical reasoning
- **Feature Engineering**: 15+ derived features
- **Quality Scoring**: Data reliability metrics

### 2. ML Prediction Component
- **Primary Model**: XGBoost Classifier
- **Backup Model**: Random Forest
- **Features**: 25+ medical + environmental features
- **Output**: Risk scores, urgency levels, contributing factors

### 3. LLM Reasoning Component
- **Model**: Llama-3.2-3B or Mistral-7B
- **Purpose**: Generate human-readable explanations
- **Integration**: Ollama (local) or HuggingFace API
- **Prompt Engineering**: Medical context-aware templates

### 4. Database Schema
- **Normalized Design**: 6 core tables
- **Relationship Tracking**: Patient → Location → Resources
- **Audit Trail**: Decision history and explanations
- **Indexes**: Optimized for real-time queries

### 5. Visual Analytics
- **Power BI Integration**: Pre-designed templates
- **Alternative**: Plotly/Dash dashboard
- **Key Visuals**: 8 critical decision-support charts

## 🚀 Quick Start

```bash
# Setup environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Initialize database
python src/database/init_db.py

# Process data
python src/pipeline/run_pipeline.py --medical data/medical.csv --environmental data/environmental.csv

# Run prioritization
python src/models/prioritize.py --output results/prioritization.json

# Generate explanations
python src/reasoning/explain.py --input results/prioritization.json

# Launch dashboard (optional)
python src/dashboard/app.py
```

## 📁 Project Structure

```
DataXscape_Backtrackers/
├── data/
│   ├── raw/                    # Raw medical & environmental data
│   ├── processed/              # Cleaned and engineered features
│   └── output/                 # Final prioritization results
├── src/
│   ├── data_processing/        # Data cleaning & feature engineering
│   ├── database/               # Schema, models, and queries
│   ├── models/                 # ML prediction models
│   ├── reasoning/              # LLM integration & explanation
│   ├── analytics/              # Visual analytics generation
│   ├── pipeline/               # End-to-end orchestration
│   └── utils/                  # Helper functions
├── powerbi/                    # Power BI templates and datasets
├── notebooks/                  # Exploratory analysis
├── tests/                      # Unit and integration tests
├── docs/                       # Technical documentation
└── config/                     # Configuration files
```

## 🎯 Key Features

### Medical Intelligence
- ✅ Injury severity assessment with multi-factor weighting
- ✅ Vital signs stability scoring
- ✅ Mobility constraint evaluation
- ✅ Infection risk prediction
- ✅ Age-adjusted vulnerability scoring

### Environmental Intelligence
- ✅ Terrain accessibility impact calculation
- ✅ Evacuation time estimation
- ✅ Resource availability stress testing
- ✅ Staff capacity utilization
- ✅ Communication delay adjustment

### Explainable AI
- ✅ Per-patient prioritization reasoning
- ✅ Factor contribution breakdown
- ✅ Medical justification generation
- ✅ Alternative scenario analysis
- ✅ Confidence scoring

## 📈 Evaluation Metrics

- **Medical Accuracy**: Critical case identification rate
- **System Performance**: Processing time per 1000 patients
- **Explainability Score**: Judge feedback on reasoning clarity
- **Resource Optimization**: Supply-demand alignment accuracy
- **Edge Case Handling**: Performance on complex scenarios

## 🔧 Technology Stack

- **Language**: Python 3.10+
- **ML Framework**: scikit-learn, XGBoost
- **LLM**: Ollama (Llama/Mistral) or HuggingFace Transformers
- **Database**: SQLite (dev) / PostgreSQL (prod)
- **Analytics**: Plotly, Pandas, Power BI
- **API**: FastAPI (optional)
- **Testing**: pytest

## 📝 Hackathon Deliverables

1. ✅ Complete working system with all components
2. ✅ Comprehensive documentation and architecture diagrams
3. ✅ Power BI-ready datasets with visual templates
4. ✅ Model explanation and justification report
5. ✅ Demo video script and presentation deck
6. ✅ GitHub repository with reproducible code

## 🏆 Competitive Advantages

1. **Medical Credibility**: Logic-based reasoning, not black-box
2. **Explainability**: Every decision has a justification
3. **Scalability**: Modular design for production deployment
4. **Real-world Ready**: Hospital command-center quality
5. **Open Source**: No proprietary dependencies

## 📞 Contact

Team: DataXscape Backtrackers
Hackathon: Round 2 – Medical Prioritization
