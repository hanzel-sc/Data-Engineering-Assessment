# Education Data Warehouse - ETL Pipeline

A lightweight, fully automated Data Warehouse ETL pipeline built with **Python + SQLite + Pandas**. It integrates three education-domain data sources, performs ETL, creates a Star Schema warehouse, and runs analytical queries.

---

## 1. Source Datasets and Database Tables

The project integrates three heterogeneous data sources from the Education domain.

| Source | Type | Description |
|--------|------|-------------|
| `student.db` | SQLite Database | A local SQLite database created dynamically. It contains a `Students` table populated with fake student records (names, courses, departments, and cities) generated using the `Faker` library. |
| [Universities API](http://universities.hipolabs.com/search?country=India) | REST API | Public API endpoint providing listings of universities in India (name, state, country, domain, and website). |
| [Students Performance in Exams](https://www.kaggle.com/datasets/spscientist/students-performance-in-exams) | Kaggle Dataset | A CSV dataset downloaded automatically via `kagglehub`. It contains demographic and exam score information for students. |

---

## 2. Data Warehouse Schema Design

The data warehouse (`warehouse.db`) is implemented in SQLite using a **Star Schema** design.

```mermaid
erDiagram
    DimStudent ||--o{ FactPerformance : "has performance"
    DimUniversity ||--o{ FactPerformance : "records performance"
    DimExam ||--o{ FactPerformance : "details exam"
    
    DimStudent {
        int student_key PK
        string student_name
        string department
        string course
        string city
    }

    DimUniversity {
        int university_key PK
        string name
        string state
        string country
        string domain
        string website
    }

    DimExam {
        int exam_key PK
        string gender
        string race
        string parent_education
        string lunch
        string prep_course
    }

    FactPerformance {
        int performance_key PK
        int student_key FK
        int university_key FK
        int exam_key FK
        float math_score
        float reading_score
        float writing_score
        float average_score
    }
```

**Note:** The three data sources are not naturally related at the row level. Surrogate key mappings are generated using a round-robin assignment strategy to construct the `FactPerformance` table. This approach is taken to demonstrate standard warehouse integration, schema creation, and fact-loading principles for the assignment.

---

## 3. ETL Process Implementation

The entire pipeline executes in memory through the following workflow:

```mermaid
flowchart TD
    %% Extract Phase
    subgraph Extract [1. Data Extraction]
        DB[(student.db)]
        API{{Universities API}}
        CSV([Kaggle CSV])
    end

    %% Transform Phase
    subgraph Transform [2. Data Transformation]
        clean[Data Cleaning\n- Standardize column names\n- Remove duplicates\n- Handle missing values\n- Convert to Title Case\n- Generate surrogate keys]
    end

    %% Load Phase
    subgraph Load [3. Data Loading]
        star[Create Star Schema\n- Load Dimension Tables\n- Populate Fact Table]
        WH[(warehouse.db)]
    end

    %% Flow
    DB --> clean
    API --> clean
    CSV --> clean
    
    clean --> star
    star --> WH
    
    %% Styling
    classDef database fill:#f9f,stroke:#333,stroke-width:2px;
    classDef process fill:#bbf,stroke:#333,stroke-width:2px;
    class DB,WH database;
    class clean,star process;
```

---

## 4. Sample Analytical Queries and Outputs

The pipeline executes five analytical queries directly against the warehouse to demonstrate successful integration.

| # | Query | Description |
|---|-------|-------------|
| 1 | Average Math Score by Parental Education | Joins `FactPerformance` and `DimExam` to aggregate math performance based on parents' education level. |
| 2 | Average Reading Score by Lunch Type | Joins `FactPerformance` and `DimExam` to aggregate reading performance based on standard vs. free/reduced lunch. |
| 3 | Top 10 Universities by State | Aggregates the `DimUniversity` dimension to count institutions per state. |
| 4 | Students by Department | Aggregates the `DimStudent` dimension to count students grouped by academic department. |
| 5 | Average Overall Score by Gender | Joins `FactPerformance` and `DimExam` to calculate the average of all three scores grouped by gender. |

---

## Project Structure

```text
Assignment/
├── main.py              # Entry point - runs all stages sequentially
├── database.py          # Creates student.db with Faker
├── etl.py               # Extracts & transforms all sources
├── warehouse.py         # Creates Star Schema & loads data
├── queries.py           # Analytical SQL queries
├── requirements.txt     # Python dependencies
├── README.md            # This documentation file
└── data/
    ├── student.db       # Source database (auto-generated on run)
    └── warehouse.db     # Data warehouse (auto-generated on run)
```
