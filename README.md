
# NutriOS

NutriOS is an AI-powered nutrition planning system that combines deterministic health calculations, Retrieval-Augmented Generation (RAG), prompt-engineered multi-agent workflows using CrewAI, and structured JSON outputs to generate personalized nutrition recommendations.

The system uses ChromaDB and LangChain for knowledge retrieval, Groq-hosted LLMs for reasoning, and specialized AI agents responsible for nutrition analysis, meal planning, habit coaching, and result validation.

---

## 🎥 Demo

[▶ Watch Demo Video](https://www.youtube.com/watch?v=dfWCv4cRqEA)

---

### System Flow

User Input  
→ Deterministic Calculations  
→ RAG Retrieval (ChromaDB + LangChain)  
→ Multi-Agent Workflow (CrewAI)  
→ Structured JSON Output  
→ Streamlit Visualization

--- 

## 🚀 Features

### Personalized Nutrition Planning
Users provide personal information such as:
* Age
* Weight
* Height
* Activity level
* Dietary preferences
* Allergies
* Foods they dislike
The system uses this information to generate tailored recommendations instead of generic responses.

### Deterministic Health Calculations
Before AI processing begins, the backend performs standard health calculations using Python logic, including:

* BMI (Body Mass Index)
* BMR (Basal Metabolic Rate)
* TDEE (Total Daily Energy Expenditure)
* Calorie targets
* Macronutrient distribution
This creates a structured baseline before the AI workflow starts.

### Retrieval-Augmented Generation
NutriOS uses ChromaDB and LangChain to search a local nutrition knowledge base.
Relevant nutrition information is retrieved and passed to the AI workflow, helping the system generate recommendations based on reference material instead of relying only on model knowledge.

### Multi-Agent AI Workflow
NutriOS uses a multi-agent workflow instead of relying on a single AI response.
Each agent has a dedicated role:
* **Nutrition Expert** – analyzes nutritional needs and targets.
* **Meal Planner** – creates meal recommendations based on preferences and restrictions.
* **Habit Coach** – suggests habits and lifestyle improvements.
* **Health Reviewer** – reviews the final output for consistency and safety.

### Prompt Engineering
Each agent uses a role-specific system prompt.
This helps control agent behavior, separate responsibilities, and keep the generated plan more consistent.

### Structured JSON Output
The AI output is converted into structured JSON data, allowing the Streamlit frontend to reliably render recommendations, metrics, plans, and insights in a clear visual format.

### Real-Time AI Workspace
The frontend shows the AI workflow while it is running.
Users can follow each agent through different execution states:
* Waiting
* Running
* Completed
This creates a more transparent AI workspace experience instead of showing only the final result.

---

## 🛠️ Technology Stack

### Backend
* FastAPI
* Python
* Pydantic

### AI & Orchestration
* Groq API
* Llama models
* CrewAI
* Multi-agent architecture
* Prompt engineering

### Knowledge Retrieval
* ChromaDB
* LangChain
* Local RAG knowledge base

### Frontend
* Streamlit
* Custom CSS

---

## ⚡ Getting Started

To run the project locally:
```bash
git clone <repository-url>
cd NutriOS

python -m venv .venv
pip install -e ".[dev,streamlit-ui]"

# Configure your Groq API key in .env
python -m nutrios.rag

uvicorn nutrios.main:app --reload
streamlit run streamlit_app.py
```


---

## 🔮 Future Roadmap

* Long-term coaching memory
* Enhanced visualizations and dashboards
* Interactive daily nutrition programs
* Mobile application
