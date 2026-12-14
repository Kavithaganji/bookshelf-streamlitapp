
# 📚 The Story Behind the Shelf

### A Data-Driven Journey Through Books, Readers, and Literary Trends

An interactive literary analytics dashboard built using **Python, Streamlit, Pandas, Plotly, and AWS S3** to explore book popularity, reader engagement, ratings, and publication trends.

This project demonstrates an end-to-end data pipeline, from extracting book metadata using the **Open Library Search API** to cleaning and transforming the data, storing it in **AWS S3 in Parquet format**, and visualizing it through an interactive Streamlit application.

## 📌 Project Overview

What makes a book popular? How do reader ratings vary across literary categories? Is there a relationship between book length and reader engagement?

**The Story Behind the Shelf** explores these questions through interactive visualizations, allowing users to filter literary collections, compare books and authors, and discover patterns in reader preferences.

## 🏗️ Data Pipeline Architecture

```text
Open Library Search API
          |
          v
Python Data Ingestion Pipeline
          |
          v
Data Cleaning & Transformation
        (Pandas)
          |
          v
Curated Dataset (Parquet)
          |
          v
       AWS S3
          |
          v
     Boto3 / Python
          |
          v
 Streamlit Application
          |
          v
Interactive Analytics Dashboard
```

## 🔄 Data Processing Workflow

1. **Data Extraction:** Book metadata is retrieved from the Open Library Search API using Python.

2. **Data Transformation:** Raw JSON data is processed using Pandas, including data cleaning, deduplication, handling missing values, and deriving additional analytical features.

3. **Cloud Storage:** The curated dataset is converted into **Parquet format** and uploaded to an AWS S3 bucket.

4. **Data Retrieval:** The Streamlit application uses **Boto3** to retrieve the Parquet dataset from S3 and load it into a Pandas DataFrame.

5. **Data Visualization:** Streamlit and Plotly are used to develop interactive dashboards for exploring literary trends and reader engagement.

To improve application responsiveness, data loading is wrapped in Streamlit's `@st.cache_data` decorator, preventing unnecessary repeated downloads from AWS S3 during widget interactions.

## 📊 Dashboard Features

### 1. Collection Overview

- Six KPI metrics: Total Books, Unique Authors, Average Rating, Median Pages, Total Ratings, and Want to Read.
- Interactive bar chart ranking popular books and authors.
- Flexible ranking metrics, including total ratings, average rating, and reader interest.
- Donut chart showing the percentage distribution of books across average-rating ranges.

### 2. Publication Trends

- Interactive line chart showing publication patterns over time.
- Option to analyze publication counts by year or decade.
- Helps identify how books in the curated collection are distributed across publication periods.

### 3. Reader Analytics

- Histogram showing the distribution of book lengths.
- Median page count reference line.
- Interactive scatter plot exploring the relationship between book length and average rating.
- Bubble sizes representing the number of ratings.
- Pearson correlation analysis to evaluate the relationship between book length and ratings.

### 4. Book Explorer

- Search books by title or author.
- Sort books by ratings, popularity, publication year, or title.
- View book metadata, ratings, edition counts, and reader interest.
- Access individual book records through Open Library links.

### Global Filters

The dashboard includes two global filters:

- **Literary Category:** Filter books by one or more genres.
- **Available Language:** Filter books based on available edition languages.

These filters dynamically update all KPIs and visualizations across the dashboard.

## 🛠️ Technologies Used

| Technology | Purpose |
|------------|---------|
| Python | Data ingestion, processing, and application development |
| Open Library API | Book metadata source |
| Pandas | Data cleaning, transformation, and analysis |
| AWS S3 | Cloud storage for curated datasets |
| Parquet / PyArrow | Columnar data storage and retrieval |
| Boto3 | Accessing Parquet files stored in AWS S3 |
| Streamlit | Interactive dashboard development |
| Plotly | Interactive data visualizations |
| Git & GitHub | Version control and project management |

## 📁 Project Structure

```text
bookshelf-streamlitapp/
│
├── .streamlit/
│   └── config.toml
│
├── notebooks/
│   └── ingestion_pipeline.ipynb
│
├── src/
│   ├── filters.py
│   ├── metrics.py
│   ├── s3_utils.py
│   └── visualizations.py
│
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

**Note:** Local datasets, AWS environment configuration, and Python virtual environments are excluded from GitHub using `.gitignore`.

## 🚀 Running the Application Locally

### 1. Clone the repository

```bash
git clone https://github.com/Kavithaganji/bookshelf-streamlitapp.git
cd bookshelf-streamlitapp
```

### 2. Create a Python virtual environment

```bash
python -m venv .venv
```

Activate the virtual environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure AWS S3 access

Create a `.env` file in the project root containing the required S3 configuration:

```env
S3_BUCKET=your-s3-bucket-name
S3_KEY=your-parquet-file-path
AWS_DEFAULT_REGION=your-aws-region
```

Configure AWS credentials securely using an AWS CLI profile, environment variables, or an IAM role.

**Never commit AWS credentials or the `.env` file to GitHub.**

### 5. Run the Streamlit application

```bash
python -m streamlit run app.py
```

The application will be available locally at:

http://localhost:8501

## 💡 Key Learnings

This project demonstrates:

- Building an end-to-end data pipeline from REST API ingestion to cloud storage.
- Processing semi-structured JSON data using Python and Pandas.
- Storing curated analytical data in AWS S3 using Parquet format.
- Integrating cloud-based datasets with Streamlit applications.
- Creating interactive data visualizations using Plotly.
- Implementing global filters and dynamic KPI calculations.
- Applying the visualization principle **"Overview first, zoom and filter, then details on demand."**
- Improving application responsiveness using Streamlit data caching.

## 📚 Data Source and Limitations

Data is sourced from the [Open Library Search API](https://openlibrary.org/dev/docs/api/search).

The dashboard analyzes a curated sample of literary works rather than the complete Open Library collection.

Reader engagement measures reflect Open Library activity and should not be interpreted as commercial book sales. Missing metadata may affect individual calculations, and findings cannot necessarily be generalized to the entire publishing industry.

---

**Built with Python, Streamlit, Plotly, Pandas, and AWS S3.**

*Turning book metadata into meaningful literary insights.*
