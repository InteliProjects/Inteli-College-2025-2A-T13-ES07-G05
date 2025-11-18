import mongodb as db

def connect(){
    
}
CREATE TABLE IF NOT EXISTS atendente (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    role VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS cliente (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    role VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS atendimento (
    id SERIAL PRIMARY KEY,
    cliente_id INT NOT NULL,
    atendente_id INT NOT NULL,
    subject VARCHAR(255),
    status VARCHAR(50) DEFAULT 'open',
    priority VARCHAR(50) DEFAULT 'medium',
    tags TEXT,
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    closed_at TIMESTAMP NULL,
    metrics TEXT,
    FOREIGN KEY (cliente_id) REFERENCES cliente (id),
    FOREIGN KEY (atendente_id) REFERENCES atendente (id)
);

CREATE TABLE IF NOT EXISTS chamadas (
    id SERIAL PRIMARY KEY,
    atendimento_id INT NOT NULL,
    topic VARCHAR(255),
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ended_at TIMESTAMP NULL,
    messages TEXT,
    meta TEXT,
    stars INT CHECK (stars BETWEEN 1 AND 5),
    FOREIGN KEY (atendimento_id) REFERENCES atendimento (id)
);

CREATE INDEX IF NOT EXISTS idx_atendimento_cliente ON atendimento (cliente_id);
CREATE INDEX IF NOT EXISTS idx_atendimento_atendente ON atendimento (atendente_id);
CREATE INDEX IF NOT EXISTS idx_chamadas_atendimento ON chamadas (atendimento_id);
