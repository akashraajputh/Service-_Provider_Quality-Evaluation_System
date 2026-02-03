-- Service Provider Quality Evaluation System (SPQES) SQL Schema

-- Table to store service provider information
CREATE TABLE providers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table to store evaluation inputs for each provider
CREATE TABLE evaluations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    provider_id INTEGER NOT NULL,
    years_experience INTEGER NOT NULL CHECK (years_experience >= 0),
    completed_projects INTEGER NOT NULL CHECK (completed_projects >= 0),
    skill_level VARCHAR(20) NOT NULL CHECK (skill_level IN ('Beginner', 'Intermediate', 'Advanced')),
    client_rating DECIMAL(2,1) NOT NULL CHECK (client_rating >= 1.0 AND client_rating <= 5.0),
    profile_completeness INTEGER NOT NULL CHECK (profile_completeness >= 0 AND profile_completeness <= 100),
    quality_score DECIMAL(5,2) NOT NULL CHECK (quality_score >= 0 AND quality_score <= 100),
    quality_category VARCHAR(10) NOT NULL CHECK (quality_category IN ('Low', 'Medium', 'High')),
    evaluated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (provider_id) REFERENCES providers(id) ON DELETE CASCADE
);

-- Index for faster queries on provider evaluations
CREATE INDEX idx_provider_evaluations ON evaluations(provider_id, evaluated_at);

-- Sample data insertion
INSERT INTO providers (name, email) VALUES
('John Doe', 'john.doe@example.com'),
('Jane Smith', 'jane.smith@example.com');

INSERT INTO evaluations (provider_id, years_experience, completed_projects, skill_level, client_rating, profile_completeness, quality_score, quality_category) VALUES
(1, 5, 20, 'Advanced', 4.5, 90, 85.5, 'High'),
(2, 2, 5, 'Intermediate', 3.8, 75, 52.0, 'Medium');
