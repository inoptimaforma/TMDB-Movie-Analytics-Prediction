# TMDB Movie Analytics & Revenue Prediction

**Course:** Introduction to Data Mining and Storage

**Project Type:** Team Final Project

**Team Size:** 2 students

## Live Dashboard

[Open the Live Dashboard](https://tmdb-movie-analytics-predictiongit-dhjp9nttdv2hgpvorxj9gm.streamlit.app/)

## 1. Project Overview

Our team developed an end-to-end data mining and
storage system using historical movie data.

The project includes data cleaning, database storage,
SQL analysis, exploratory data analysis, machine
learning, and an interactive dashboard.

Our main objective is to analyze movie characteristics
and financial performance and predict movie revenue
using regression models.

## 2. Dataset

**Dataset:** TMDB 5000 Movie Dataset

**Source:** Kaggle

https://www.kaggle.com/datasets/tmdb/tmdb-movie-metadata

The original dataset contains two CSV files:

| File | Records | Columns |
|---|---:|---:|
| tmdb_5000_movies.csv | 4,803 | 20 |
| tmdb_5000_credits.csv | 4,803 | 4 |

The movies dataset contains information about budgets,
revenue, genres, release dates, ratings, and other
movie characteristics.

The credits dataset contains information about
movie cast and crew.

The datasets are connected through movie identifiers.

## 3. Technologies

- Python
- pandas and NumPy
- DuckDB and SQL
- DBeaver
- Matplotlib and Seaborn
- SciPy
- Scikit-learn
- Joblib
- Plotly
- Streamlit
- Jupyter Notebook

## 4. Project Structure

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

## 5. Data Cleaning

We used Python and pandas to prepare the original
datasets for database storage and analysis.

The main data cleaning operations included:

- Inspection of dataset dimensions and data types.
- Identification of missing values.
- Duplicate record and identifier validation.
- Conversion of numeric columns and release dates.
- Treatment of invalid financial and runtime values.
- Parsing of JSON-formatted columns.
- Extraction of genres, directors, and cast information.
- Merging movie and credits datasets.
- Feature engineering.
- Validation of primary and foreign keys.
- Export of cleaned datasets.

Zero budget and revenue values were treated as missing
financial information.

Financial values below USD 1,000 were flagged and
treated as missing for financial analysis. This threshold
is an analytical assumption rather than confirmation
that these values are incorrect.

The original data was retained.

## 6. Database Design

Our project uses DuckDB as its relational database.

The database contains three related tables:

| Table | Description | Primary Key |
|---|---|---|
| movies | Movie characteristics and financial information | movie_id |
| genres | Unique genre identifiers and names | genre_id |
| movie_genres | Relationships between movies and genres | movie_id, genre_id |

The movie_genres table contains two foreign keys:

- movie_id references movies.movie_id.
- genre_id references genres.genre_id.

### Database Schema

![Database Schema](reports/schema.png)

### SQL Files

- [Database Schema](sql/schema.sql)
- [SQL Queries](sql/queries.sql)

## 7. Exploratory Data Analysis

We performed exploratory data analysis to investigate:

- Movie release trends.
- Budget and revenue distributions.
- Rating distributions.
- Genre frequency.
- Financial performance by genre.
- Budget and revenue relationships.
- Estimated return on investment.
- Correlations between movie characteristics.

The dataset contains 4,803 movies and 20 unique genres.

A total of 3,211 movies have eligible financial data,
representing 66.85% of the dataset.

The observed budget-revenue correlation is 0.7046,
indicating a positive relationship between production
budget and movie revenue.

The visualizations are available in `reports/figures/`.

## 8. Machine Learning

### Data Mining Task

Supervised learning: Regression.

### Target Variable

Movie revenue in USD.

### Input Features

The candidate features include:

- Production budget.
- Runtime.
- Release year.
- Release month.
- Genre count.
- Encoded movie genres.

Feature selection differs between model pipelines.

Post-release ratings, popularity, vote counts, profit,
and ROI were excluded from predictive features to
reduce data leakage.

### Models

We evaluated the following regression models:

1. Dummy Regressor (Baseline).
2. Linear Regression.
3. Budget-Only Linear Regression.
4. Random Forest Regressor.
5. Tuned Random Forest Regressor.

### Evaluation Strategy

- Training observations: 2,568.
- Testing observations: 643.
- Training/testing split: 80/20.
- Random state: 42.
- Cross-validation: 5 folds.
- Hyperparameter tuning: GridSearchCV.
- Model selection based on cross-validation RMSE.
- Final evaluation using held-out test data.

### Evaluation Metrics

- MAE: Mean Absolute Error.
- RMSE: Root Mean Squared Error.
- R²: Coefficient of Determination.

## 9. Interactive Dashboard

Our Streamlit dashboard contains six pages:

| Page | Description |
|---|---|
| Overview | Dataset statistics and movie trends |
| Movie Explorer | Movie search, filtering, and individual movie information |
| Genre Analysis | Comparison of movie genres |
| Financial Analysis | Budget, revenue, and financial relationships |
| Revenue Prediction | Interactive movie revenue prediction |
| Model Evaluation | Model comparison and evaluation metrics |

The dashboard presents the results of our data
analysis and machine learning models.

## 10. Installation and Usage

### Step 1: Clone the Repository

```bash
git clone https://github.com/inoptimaforma/TMDB-Movie-Analytics-Prediction.git
```

```bash
cd TMDB-Movie-Analytics-Prediction
```

### Step 2: Install Dependencies

Use Python 3.13.

```bash
python -m pip install -r requirements.txt
```

### Step 3: Run the Dashboard

Make sure the DuckDB database and trained model files
are available.

```bash
python -m streamlit run app.py
```

Open the following address in a browser:

http://localhost:8501

If a database lock occurs, disconnect DBeaver
before launching the application.

## 11. Reproducing the Project

Download the original dataset from Kaggle and place
both CSV files in `data/raw/`.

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

Alternatively, the project can be rebuilt using:

```bash
python rebuild.py
```

After rebuilding, launch the Streamlit dashboard.

## 12. Limitations

- The dataset represents a historical selection of movies.
- Missing financial information may introduce selection bias.
- Financial values are not adjusted for inflation.
- Marketing and distribution costs are unavailable.
- Revenue minus budget is only a proxy for profit.
- Correlation does not imply causation.
- A random train-test split does not establish future
  forecasting accuracy.
- Model predictions are estimates rather than guaranteed
  financial outcomes.

## 13. AI Usage

Our team used AI tools for technical assistance,
code suggestions, clarification, and debugging.

Examples of AI usage, identified errors, and
corrections are documented in [AI_LOG.md](AI_LOG.md).

<!-- CURRENT RESULTS -->
## Current Results

| Model | MAE (USD) | RMSE (USD) | R² |
|---|---:|---:|---:|
| Dummy Regressor | 124,566,244.09 | 227,455,450.83 | -0.0057 |
| Linear Regression | 85,515,969.65 | 161,785,808.23 | 0.4912 |
| Random Forest | 84,035,745.62 | 158,097,680.23 | 0.5141 |
| Budget-Only Linear Regression | 84,398,544.65 | 165,165,346.37 | 0.4697 |
| Tuned Random Forest | 81,895,625.30 | 156,656,466.75 | 0.5230 |

The Tuned Random Forest was selected based on
training cross-validation RMSE.

Compared with the baseline, the selected model
achieved:

- MAE improvement: 34.26%.
- RMSE improvement: 31.13%.
- R²: 0.5230.

The selected model achieved lower prediction errors
than the baseline on the held-out test dataset.
