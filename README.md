# TMDB Movie Analytics & Revenue Prediction

## Live Dashboard

The interactive dashboard is publicly available on Streamlit Community Cloud.

[Open the Live Dashboard](https://tmdb-movie-analytics-predictiongit-dhjp9nttdv2hgpvorxj9gm.streamlit.app/)

## 1. Project Overview

This project is an end-to-end data mining and storage
system developed for the course Introduction to Data
Mining and Storage.

The project explores historical movie data, investigates
relationships between movie characteristics and financial
performance, and develops machine learning models to
predict movie revenue.

The final product is an interactive Streamlit dashboard
that combines database records, exploratory data analysis,
financial statistics and machine learning predictions.

## 2. Project Objectives

- Collect and investigate real-world movie data.
- Clean and transform raw data using Python and pandas.
- Design a relational database using DuckDB.
- Perform SQL-based data analysis.
- Explore movie characteristics and financial trends.
- Develop regression models for revenue prediction.
- Compare machine learning models against a baseline.
- Present the results through an interactive dashboard.

## 3. Research Questions

1. What is the relationship between movie budget and revenue?
2. How does financial performance differ across movie genres?
3. How are audience ratings associated with movie revenue?
4. Can machine learning models predict movie revenue more
   accurately than a simple baseline model?

## 4. Dataset

**Dataset:** TMDB 5000 Movie Dataset

**Source:** Kaggle

https://www.kaggle.com/datasets/tmdb/tmdb-movie-metadata

The original dataset contains two CSV files:

| File | Records | Columns |
|---|---:|---:|
| tmdb_5000_movies.csv | 4,803 | 20 |
| tmdb_5000_credits.csv | 4,803 | 4 |

The movies dataset contains information about budgets,
revenue, genres, release dates, ratings and other movie
characteristics.

The credits dataset contains information about movie
cast and crew.

The two datasets are connected through movie identifiers.

## 5. Technologies

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| pandas | Data cleaning and transformation |
| NumPy | Numerical operations |
| DuckDB | Relational database |
| SQL | Database queries and analysis |
| DBeaver | Database inspection |
| Matplotlib | Data visualization |
| Seaborn | Statistical visualization |
| SciPy | Statistical analysis |
| Scikit-learn | Machine learning |
| Joblib | Model serialization |
| Plotly | Interactive visualization |
| Streamlit | Dashboard development |
| Jupyter Notebook | Development environment |

## 6. Project Architecture

```text
Raw CSV Files
      |
      v
Data Exploration
      |
      v
Data Cleaning and Feature Engineering
      |
      v
Processed Data
      |
      v
DuckDB Database
      |
      +-------------------+
      |                   |
      v                   v
SQL Analysis       Exploratory Analysis
      |                   |
      +-------------------+
                |
                v
        Machine Learning
                |
                v
        Streamlit Dashboard
```

## 7. Project Structure

```text
TMDB-Movie-Analytics-Prediction/
|
|-- data/
|   |-- raw/
|   |-- processed/
|
|-- database/
|   |-- movies.duckdb
|
|-- notebooks/
|   |-- 01_data_exploration.ipynb
|   |-- 02_data_cleaning.ipynb
|   |-- 03_database_creation.ipynb
|   |-- 04_eda.ipynb
|   |-- 05_machine_learning.ipynb
|
|-- models/
|   |-- revenue_model.pkl
|   |-- feature_columns.pkl
|   |-- model_metadata.json
|
|-- reports/
|   |-- figures/
|   |-- sql_results/
|   |-- eda_results/
|   |-- ml_results/
|   |-- schema.png
|   |-- final_report.pdf  
|
|-- sql/
|   |-- schema.sql
|   |-- queries.sql
|
|-- app.py
|-- rebuild.py
|-- generate_report.py
|-- REBUILD_WINDOWS.bat
|-- requirements.txt
|-- README.md
|-- AI_LOG.md
|-- .gitignore
|-- .gitattributes
```

## 8. Data Cleaning

The following data preparation operations were performed:

- Inspection of dataset dimensions and data types.
- Identification of missing values.
- Duplicate record and identifier validation.
- Conversion of numeric columns.
- Treatment of invalid financial and runtime values.
- Conversion of release dates.
- Extraction of release year and release month.
- Parsing of JSON-formatted columns.
- Extraction of genres, directors and cast information.
- Merging movie and credits datasets.
- Feature engineering.
- Validation of primary and foreign keys.
- Export of cleaned datasets.

Zero budget and revenue values were treated as missing
financial information rather than confirmed zero-dollar
budgets or revenue.

Financial values below USD 1,000 are flagged and treated as missing for analysis, not asserted to be errors. All movies and raw files are retained. Threshold sensitivity is exported for USD 1, 1,000 and 10,000. Legitimate large outliers are retained.

## 9. Database Design

The project uses DuckDB as its relational database.

The database contains three tables. Multivalued text and derived financial fields are intentionally denormalized for analytical convenience.

### movies

Stores movie characteristics, financial information,
release dates, ratings and extracted metadata.

Primary key: movie_id

### genres

Stores unique genre identifiers and genre names.

Primary key: genre_id

### movie_genres

Represents the many-to-many relationship between
movies and genres.

Composite primary key: movie_id, genre_id

Foreign keys:

- movie_id references movies.movie_id
- genre_id references genres.genre_id

### Entity Relationship Diagram

![Database Schema](reports/schema.png)

The database structure is defined in:

- sql/schema.sql
- sql/queries.sql

## 10. Exploratory Data Analysis

The exploratory analysis investigates:

- Movie release trends.
- Budget and revenue distributions.
- Rating distributions.
- Genre frequency.
- Financial performance by genre.
- Budget categories.
- Revenue above budget rates.
- Estimated return on investment.
- Pearson and Spearman correlations.
- Relationships between movie characteristics and revenue.

Visualizations are available in reports/figures/.

## 11. Machine Learning

### Mining Task

Supervised learning: Regression.

### Target Variable

Movie revenue in USD.

### Input Features

- Production budget
- Runtime
- Release year
- Release month
- Genre count
- Encoded movie genres

Post-release ratings, popularity and vote counts were
excluded from the predictive features.

Profit and ROI were also excluded because they directly
depend on the target variable.

### Models

1. Dummy Regressor — baseline model.
2. Linear Regression.
3. Random Forest Regressor.
4. Tuned Random Forest Regressor.
5. Budget-Only Linear Regression.

### Evaluation Strategy

- Training and testing split: 80/20.
- Random state: 42.
- Cross-validation: 5 folds.
- Hyperparameter tuning: GridSearchCV.
- Model selection based on training cross-validation RMSE.
- Final evaluation using held-out test data.

### Evaluation metrics

MAE, RMSE and R² are generated by notebook 05. The current results section is appended automatically after rebuilding. A paired bootstrap compares linear and selected model errors; it does not establish universal superiority.

## 12. Interactive Dashboard

The Streamlit application contains six pages.

### Overview

Dataset statistics, movie release trends, genre
distribution and financial performance.

### Movie Explorer

Movie search, filtering, sorting and individual
movie information.

### Genre Analysis

Comparison of genres by revenue, budget, ratings
and estimated ROI.

### Financial Analysis

Budget and revenue relationships, financial categories,
annual trends and correlation analysis.

### Revenue Prediction

Interactive revenue estimation using the selected
machine learning model.

### Model Evaluation

Model comparison, evaluation metrics, cross-validation,
residual analysis and feature importance.

## 13. Installation

Open a terminal in the project directory. Use Python 3.13. The project includes a generated database and trained model files. Rebuild the project if the data or notebooks are modified.
Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

## 14. Running the Dashboard

Make sure the DuckDB database and trained model files
are available.

Disconnect DBeaver from the database before launching
the application if a database lock occurs.

Run:

```bash
python -m streamlit run app.py
```

Open the application in a browser:

http://localhost:8501

## 15. Reproducing the Project

Download the original dataset from Kaggle and place
both CSV files in data/raw/.

Open Jupyter Notebook:

```bash
python -m notebook
```

Execute the notebooks in the following order:

1. 01_data_exploration.ipynb
2. 02_data_cleaning.ipynb
3. 03_database_creation.ipynb
4. 04_eda.ipynb
5. 05_machine_learning.ipynb

Paths are detected automatically from the project directory. Use Python 3.13 and run `python rebuild.py` to execute all notebooks and generate the report automatically.

After running the notebooks, launch app.py using
Streamlit.

## 16. Limitations

- The dataset represents a historical selection of movies
  rather than the entire global movie industry.
- Missing financial records reduce the available training
  dataset and may introduce selection bias.
- Revenue and budget are not adjusted for inflation.
- Marketing and distribution costs are unavailable.
- Revenue minus budget is only a profit proxy.
- Movies can belong to multiple genres.
- Statistical correlation does not establish causation.
- Random train-test splitting does not establish future
  forecasting accuracy.
- Predictions outside the training data range may be
  unreliable.
- Machine learning predictions are estimates rather
  than guaranteed financial outcomes.

## 17. AI Usage

AI tools were used to assist with project planning,
code development, debugging and documentation.

AI-generated suggestions and identified issues are
documented in AI_LOG.md.

## 18. Course Information

Course: Introduction to Data Mining and Storage

Project type: Team Final Project

Dataset: TMDB 5000 Movie Dataset

<!-- CURRENT RESULTS -->
## Current results

| Model | MAE (USD) | RMSE (USD) | R² |
|---|---:|---:|---:|
| Dummy Regressor | 124,566,244.09 | 227,455,450.83 | -0.0057 |
| Linear Regression | 85,515,969.65 | 161,785,808.23 | 0.4912 |
| Random Forest | 84,035,745.62 | 158,097,680.23 | 0.5141 |
| Budget-Only Linear Regression | 84,398,544.65 | 165,165,346.37 | 0.4697 |
| Tuned Random Forest | 81,895,625.30 | 156,656,466.75 | 0.5230 |

Selected by training CV: Tuned Random Forest

```text

TMDB MOVIE ANALYTICS
EXPLORATORY DATA ANALYSIS FINDINGS

1. Dataset Overview

Total movies: 4,803
Unique genres: 20
Movies with financial data: 3,211
Financial coverage: 66.85%

2. Financial Analysis

Average budget: $40,863,033.81
Median budget: $25,000,000.00
Average revenue: $121,916,489.09
Median revenue: $55,987,321.00

3. Correlation Analysis

Budget-revenue correlation: 0.7046
Rating-revenue correlation: 0.1891
Runtime-revenue correlation: 0.2320

4. Genre Analysis

Highest average revenue genre:
Animation

Average revenue:
$281,916,468.65

Highest observed median estimated ROI genre (descriptive, not a significance test):
Music

Median estimated ROI:
212.30%

5. Release Month Analysis

Highest average revenue month:
Jun

6. Financial Performance

Movies with revenue above budget:
75.71%

7. Machine Learning Preparation

Target: Revenue
Observations: 3,211
Predictor variables: 25

8. Limitations

- The TMDB dataset is not representative of every movie.
- Financial values below $1,000 are treated as missing for analysis; threshold is heuristic.
- Financial analysis excludes incomplete financial records.
- This exclusion may introduce selection bias.
- Revenue minus budget is only a proxy for profit.
- Estimated ROI does not represent actual investor returns.
- Financial values are not adjusted for inflation.
- Movies can belong to multiple genres.
- Genre-level observations are therefore not independent.
- Genre comparisons require at least 20 financial records.
- Annual comparisons require at least 10 financial records.
- Budget category thresholds are analytical choices.
- Correlation strength categories are heuristic.
- Correlation does not imply causation.
- Post-release variables are excluded from predictive features.
- Full-dataset EDA is descriptive, not independent model validation.
- Model preprocessing must be fitted on training data only.


TMDB MOVIE ANALYTICS
MACHINE LEARNING FINDINGS

1. DATA MINING TASK

Task: Regression
Objective: Predict movie revenue.
Target variable: Revenue in USD.

2. DATASET

Total observations: 3,211
Training observations: 2,568
Testing observations: 643
Predictor variables: 25

3. MODELS

- Dummy Regressor (Baseline)
- Linear Regression
- Budget-Only Linear Regression
- Random Forest Regressor
- Tuned Random Forest Regressor

4. VALIDATION STRATEGY

Training/testing split: 80/20
Random state: 42
Cross-validation: 5 folds

Preprocessing and hyperparameter tuning were
performed using training data only.

Model selection was based on cross-validation RMSE.

5. BASELINE PERFORMANCE

MAE: $124,566,244.09
RMSE: $227,455,450.83

6. SELECTED MODEL PERFORMANCE

Model: Tuned Random Forest

MAE: $81,895,625.30
RMSE: $156,656,466.75
R-squared: 0.5230

7. IMPROVEMENT OVER BASELINE

MAE improvement:
34.26%

RMSE improvement:
31.13%

The selected model achieved lower test RMSE than the baseline.

8. FEATURE IMPORTANCE

Most important feature according to permutation importance:
budget

Feature importance represents predictive contribution,
not a causal effect.

9. LIMITATIONS

- The dataset is historical and is not representative
  of every movie.

- Movies with missing or below-$1,000 budgets and revenues
  were excluded from the regression dataset.

- This exclusion may introduce selection bias.

- Financial values are not adjusted for inflation.

- Marketing expenses and distribution costs
  are not available.

- Post-release variables were excluded to reduce
  data leakage.

- Movie revenue is affected by factors not included
  in the dataset.

- Predictions may be inaccurate for extreme movies.

- A random train/test split does not establish
  performance on future movie releases.

- Cross-validation tuning scores may be optimistic
  because the best configuration was selected from
  multiple candidates.

- The test set was used after model selection.

- The model produces estimates rather than
  guaranteed financial outcomes.

- The model has not been validated on contemporary
  movie releases.

Paired bootstrap RMSE difference (linear minus selected): [-4,113,222, 13,384,116] USD. This is conditional on the fitted models and held-out sample; it does not establish general superiority.

10. DEPLOYMENT

The selected model and its preprocessing pipeline
were saved for integration into a Streamlit application.

Saved model: revenue_model.pkl
Saved features: feature_columns.pkl
Saved metadata: model_metadata.json

```
