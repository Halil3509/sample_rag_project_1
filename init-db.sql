-- Initialize database with pgvector extension and required tables

-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Create table for document embeddings (will be managed by LlamaIndex)
-- This is a placeholder; LlamaIndex will create its own schema

-- Create table for conversation memory
CREATE TABLE IF NOT EXISTS conversation_history (
    id SERIAL PRIMARY KEY,
    conversation_id VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL,
    content TEXT NOT NULL,
    metadata JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_conversation_id (conversation_id),
    INDEX idx_created_at (created_at)
);

-- Create table for document metadata
CREATE TABLE IF NOT EXISTS document_metadata (
    id SERIAL PRIMARY KEY,
    document_id VARCHAR(255) UNIQUE NOT NULL,
    source_file VARCHAR(500) NOT NULL,
    file_type VARCHAR(50),
    num_chunks INTEGER DEFAULT 0,
    indexed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_doc_source ON document_metadata(source_file);
CREATE INDEX IF NOT EXISTS idx_doc_indexed ON document_metadata(indexed_at);

