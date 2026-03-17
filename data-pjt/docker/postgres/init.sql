-- Create a new user 'ssafy' with a password if it does not exist
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'ssafy') THEN
        CREATE ROLE ssafy LOGIN PASSWORD 'ssafy';
    END IF;
END $$;

-- Create a database for the user
CREATE DATABASE news OWNER ssafy;



-- Connect to the database
\c news;

-- Enable the pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Grant all privileges on the database to the user
ALTER DEFAULT PRIVILEGES IN SCHEMA public
GRANT ALL ON TABLES TO ssafy;

ALTER DEFAULT PRIVILEGES IN SCHEMA public
GRANT ALL ON SEQUENCES TO ssafy;

GRANT CREATE ON SCHEMA public TO ssafy;
GRANT USAGE ON SCHEMA public TO ssafy;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO ssafy;

CREATE TABLE news_article(
    id SERIAL NOT NULL,
    title varchar(200) NOT NULL,
    writer varchar(255) NOT NULL,
    write_date timestamp without time zone NOT NULL,
    category varchar(50) NOT NULL,
    content text NOT NULL,
    url varchar(200) NOT NULL UNIQUE,
    keywords jsonb DEFAULT '[]'::json,
    embedding vector NOT NULL,
    updated_at timestamp without time zone DEFAULT now(),
    PRIMARY KEY(id)
);


ALTER TABLE news_article OWNER TO ssafy;