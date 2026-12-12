-- 01. Dataset Overview
SELECT
        COUNT(*) AS total_movies,
        COUNT(DISTINCT director) AS distinct_director_entries,
        MIN(release_year) AS earliest_year,
        MAX(release_year) AS latest_year,
        ROUND(AVG(runtime), 2) AS average_runtime,
        ROUND(AVG(vote_average), 2) AS average_rating
    FROM movies;

-- 02. Highest-Grossing Movies
SELECT
        title,
        release_year,
        budget,
        revenue,
        vote_average
    FROM movies
    WHERE revenue IS NOT NULL
    ORDER BY revenue DESC
    LIMIT 10;

-- 03. Most Expensive Movies
SELECT
        title,
        release_year,
        budget,
        revenue
    FROM movies
    WHERE budget IS NOT NULL
    ORDER BY budget DESC
    LIMIT 10;

-- 04. Movies by Genre
SELECT
        g.genre_name,
        COUNT(mg.movie_id) AS movie_count
    FROM genres g
    LEFT JOIN movie_genres mg
        ON g.genre_id = mg.genre_id
    GROUP BY g.genre_name
    ORDER BY movie_count DESC;

-- 05. Average Revenue by Genre
SELECT
        g.genre_name,
        COUNT(m.movie_id) AS movies_with_revenue,
        ROUND(AVG(m.revenue), 2) AS average_revenue,
        ROUND(MEDIAN(m.revenue), 2) AS median_revenue
    FROM movies m
    JOIN movie_genres mg
        ON m.movie_id = mg.movie_id
    JOIN genres g
        ON mg.genre_id = g.genre_id
    WHERE m.has_financial_data = TRUE
    GROUP BY g.genre_name
    HAVING COUNT(m.movie_id) >= 20
    ORDER BY average_revenue DESC;

-- 06. Financial Performance by Genre
SELECT
        g.genre_name,
        COUNT(*) AS movie_count,
        ROUND(AVG(m.budget), 2) AS average_budget,
        ROUND(AVG(m.revenue), 2) AS average_revenue,
        ROUND(AVG(m.profit), 2) AS average_profit_proxy
    FROM movies m
    JOIN movie_genres mg
        ON m.movie_id = mg.movie_id
    JOIN genres g
        ON mg.genre_id = g.genre_id
    WHERE m.has_financial_data = TRUE
    GROUP BY g.genre_name
    HAVING COUNT(*) >= 20
    ORDER BY average_revenue DESC;

-- 07. Highest-Rated Movies
SELECT
        title,
        release_year,
        vote_average,
        vote_count
    FROM movies
    WHERE vote_count >= 1000
        AND vote_average IS NOT NULL
    ORDER BY vote_average DESC, vote_count DESC
    LIMIT 15;

-- 08. Movie Releases by Year
SELECT
        release_year,
        COUNT(*) AS movie_count
    FROM movies
    WHERE release_year IS NOT NULL
    GROUP BY release_year
    ORDER BY release_year;

-- 09. Annual Financial Trends
SELECT
        release_year,
        COUNT(*) AS movie_count,
        ROUND(AVG(budget), 2) AS average_budget,
        ROUND(AVG(revenue), 2) AS average_revenue,
        ROUND(MEDIAN(revenue), 2) AS median_revenue
    FROM movies
    WHERE has_financial_data = TRUE
        AND release_year IS NOT NULL
    GROUP BY release_year
    HAVING COUNT(*) >= 10
    ORDER BY release_year;

-- 10. Financial Performance Categories
SELECT
        financial_performance,
        COUNT(*) AS movie_count,
        ROUND(
            COUNT(*) * 100.0 /
            (SELECT COUNT(*) FROM movies),
            2
        ) AS percentage_of_all_movies
    FROM movies
    GROUP BY financial_performance
    ORDER BY movie_count DESC;

-- 11. Highest Estimated ROI
SELECT
        title,
        release_year,
        budget,
        revenue,
        profit AS profit_proxy,
        roi AS estimated_roi_percentage
    FROM movies
    WHERE has_financial_data = TRUE
        AND budget >= 100000
    ORDER BY roi DESC
    LIMIT 15;

-- 12. Directors and Average Revenue
SELECT
        director,
        COUNT(*) AS movie_count,
        ROUND(AVG(revenue), 2) AS average_revenue,
        ROUND(SUM(revenue), 2) AS total_revenue,
        ROUND(AVG(vote_average), 2) AS average_rating
    FROM movies
    WHERE director IS NOT NULL
        AND revenue IS NOT NULL
    GROUP BY director
    HAVING COUNT(*) >= 5
    ORDER BY average_revenue DESC
    LIMIT 15;

-- 13. Budget Categories
WITH budget_groups AS (
        SELECT
            movie_id,
            budget,
            revenue,

            CASE
                WHEN budget < 10000000
                    THEN 'Low Budget'

                WHEN budget < 50000000
                    THEN 'Medium Budget'

                WHEN budget < 100000000
                    THEN 'High Budget'

                ELSE 'Blockbuster Budget'
            END AS budget_category

        FROM movies
        WHERE has_financial_data = TRUE
    )

    SELECT
        budget_category,
        COUNT(*) AS movie_count,
        ROUND(AVG(budget), 2) AS average_budget,
        ROUND(AVG(revenue), 2) AS average_revenue,
        ROUND(MEDIAN(revenue), 2) AS median_revenue

    FROM budget_groups
    GROUP BY budget_category
    ORDER BY average_budget;

-- 14. Movies Above Average Revenue
SELECT
        title,
        release_year,
        budget,
        revenue
    FROM movies
    WHERE has_financial_data = TRUE AND revenue > (
        SELECT AVG(revenue)
        FROM movies WHERE has_financial_data = TRUE
    )
    ORDER BY revenue DESC
    LIMIT 20;

-- 15. Top Three Movies per Genre
WITH ranked_movies AS (
        SELECT
            g.genre_name,
            m.title,
            m.revenue,

            ROW_NUMBER() OVER (
                PARTITION BY g.genre_name
                ORDER BY m.revenue DESC, m.movie_id
            ) AS revenue_rank

        FROM movies m

        JOIN movie_genres mg
            ON m.movie_id = mg.movie_id

        JOIN genres g
            ON mg.genre_id = g.genre_id

        WHERE m.has_financial_data = TRUE
    )

    SELECT
        genre_name,
        revenue_rank,
        title,
        revenue
    FROM ranked_movies
    WHERE revenue_rank <= 3
    ORDER BY genre_name, revenue_rank;

-- 16. Correlation Analysis
SELECT
        ROUND(CORR(budget, revenue), 4)
            AS budget_revenue_correlation,

        ROUND(CORR(runtime, revenue), 4)
            AS runtime_revenue_correlation,

        ROUND(CORR(vote_average, revenue), 4)
            AS rating_revenue_correlation,

        ROUND(CORR(popularity, revenue), 4)
            AS popularity_revenue_correlation

    FROM movies
    WHERE has_financial_data = TRUE;

-- 17. Missing Data Summary
SELECT
        COUNT(*) AS total_movies,

        COUNT(*) - COUNT(budget)
            AS missing_budget,

        COUNT(*) - COUNT(revenue)
            AS missing_revenue,

        COUNT(*) - COUNT(runtime)
            AS missing_runtime,

        COUNT(*) - COUNT(director)
            AS missing_director,

        COUNT(*) FILTER (
            WHERE genre_count = 0
        ) AS missing_genres,

        COUNT(*) FILTER (
            WHERE has_financial_data = TRUE
        ) AS complete_financial_records

    FROM movies;

