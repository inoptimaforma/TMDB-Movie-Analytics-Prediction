
CREATE TABLE movies (
    movie_id INTEGER PRIMARY KEY,
    title VARCHAR NOT NULL,
    original_title VARCHAR,
    original_language VARCHAR,
    release_date DATE,
    release_year INTEGER,
    release_month INTEGER,
    budget BIGINT CHECK (budget > 0),
    revenue BIGINT CHECK (revenue > 0),
    runtime DOUBLE CHECK (runtime > 0),
    popularity DOUBLE,
    vote_average DOUBLE CHECK (vote_average BETWEEN 0 AND 10),
    vote_count BIGINT,
    status VARCHAR,
    director VARCHAR,
    top_cast VARCHAR,
    company_names VARCHAR,
    country_names VARCHAR,
    main_genre VARCHAR,
    genre_count INTEGER CHECK (genre_count >= 0),
    profit BIGINT,
    roi DOUBLE,
    financial_performance VARCHAR,
    has_financial_data BOOLEAN NOT NULL
);

CREATE TABLE genres (
    genre_id INTEGER PRIMARY KEY,
    genre_name VARCHAR NOT NULL UNIQUE
);

CREATE TABLE movie_genres (
    movie_id INTEGER NOT NULL,
    genre_id INTEGER NOT NULL,

    PRIMARY KEY (movie_id, genre_id),

    FOREIGN KEY (movie_id)
        REFERENCES movies(movie_id),

    FOREIGN KEY (genre_id)
        REFERENCES genres(genre_id)
);
