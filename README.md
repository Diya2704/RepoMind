RepoMind

AI-powered GitHub repository assistant that helps developers understand and explore codebases using Retrieval-Augmented Generation (RAG) and semantic search.

Overview

RepoMind allows users to enter a GitHub username, discover repositories, select a repository, and ask questions about its codebase.

The application processes repository source code, creates vector embeddings, stores them in ChromaDB, retrieves relevant code for a user's question, and uses Google Gemini to generate an answer grounded in the retrieved repository context.

Features

GitHub username-based repository discovery

Repository ingestion and source-code processing

Semantic code search using vector embeddings

ChromaDB vector storage

Entire-repository retrieval

Project-level retrieval

Source-aware retrieval and result diversification

Conversation-aware follow-up questions

Gemini-powered answers

Source and file references in answers

Streamlit web interface

Architecture

GitHub Repository
       |
       v
Repository Ingestion
       |
       v
Code Processing and Chunking
       |
       v
Embedding Generation
       |
       v
ChromaDB
       |
       v
Semantic Retrieval
       |
       v
Relevant Repository Context
       |
       v
Google Gemini
       |
       v
Answer and Sources

How It Works

The user enters a GitHub username.

RepoMind discovers repositories associated with the username.

The user selects a repository.

RepoMind retrieves and processes supported source files.

Source files are divided into searchable chunks.

Sentence Transformers generates embeddings for the chunks.

Embeddings and metadata are stored in ChromaDB.

The user's question is converted into an embedding.

Relevant repository chunks are retrieved using semantic search.

Retrieval results are filtered and ranked based on relevance and project scope.

The retrieved context is sent to Google Gemini.

Gemini generates an answer using the repository context.

RepoMind displays the answer together with relevant source files.

Tech Stack

Technology

Purpose

Python

Core application

Streamlit

Web interface

GitHub REST API

Repository discovery and file retrieval

Google Gemini API

Answer generation

Sentence Transformers

Text and code embeddings

ChromaDB

Vector database

RAG

Retrieval-Augmented Generation

Semantic Search

Repository retrieval

Example Questions

Where is the Flask application class defined?

How is the application initialized?

Where is authentication implemented?

Which files are responsible for configuration?

How does this component interact with the rest of the application?

RepoMind can also handle follow-up questions using conversation context.

Example:

User:
Where is the Flask application class defined?

RepoMind:
The Flask class is defined in src/flask/app.py.

User:
What does its initialization do?

Project Structure

RepoMind/
|
|-- app.py
|-- config.py
|-- requirements.txt
|-- README.md
|-- .gitignore
|-- .env.example
|
|-- test_backend.py
|-- test_gemini.py
|-- test_project_retrieval.py
|
|-- src/
|   |-- github_loader.py
|   |-- repository_analyzer.py
|   |-- code_processor.py
|   |-- ingestion.py
|   |-- metadata.py
|   |-- embeddings.py
|   |-- vector_store.py
|   |-- retriever.py
|   |-- prompts.py
|   |-- rag_chain.py
|   `-- ...
|
`-- .streamlit/
    `-- config.toml

Requirements

Python 3.12 or later

Git

GitHub account

GitHub API token

Google Gemini API key

Installation

1. Clone the repository

git clone https://github.com/YOUR_USERNAME/RepoMind.git
cd RepoMind

Replace YOUR_USERNAME with your GitHub username.

2. Create a virtual environment

On Windows:

python -m venv .venv

Activate it:

.venv\Scripts\Activate.ps1

On Linux or macOS:

python3 -m venv .venv
source .venv/bin/activate

3. Install dependencies

pip install -r requirements.txt

Environment Variables

Create a .env file in the project root:

GITHUB_TOKEN=your_github_token
GEMINI_API_KEY=your_gemini_api_key

Do not commit the .env file to GitHub.

A .env.example file can be used as a template.

Running the Application

Start RepoMind with:

streamlit run app.py

Streamlit will provide a local URL, normally:

http://localhost:8501

Open the URL in your browser.

Testing

Backend Test

python test_backend.py

This verifies:

GitHub repository access

File discovery

Repository ingestion

Code processing

Chunk creation

Embedding generation

Vector storage

Semantic retrieval

Gemini Test

python test_gemini.py

This verifies the retrieval and Gemini answer-generation pipeline.

Project Retrieval Test

python test_project_retrieval.py

This verifies retrieval for the entire repository and individual projects.

Current Status

RepoMind currently has a working end-to-end implementation covering:

GitHub repository discovery

Repository ingestion

Source-code processing

Code chunking

Metadata generation

Embedding generation

ChromaDB vector storage

Semantic retrieval

Project-level filtering

Source-aware retrieval

Retrieval result diversification

Conversation-aware retrieval

Gemini answer generation

Source references

Streamlit interface

Backend and retrieval testing

Known Limitations

The current version is a local working prototype.

Some limitations include:

Large repositories may encounter GitHub API rate limits.

Very large files may require additional processing strategies.

Retrieval is currently primarily chunk-based.

Function-level and class-level indexing is not yet implemented.

Repository architecture is not yet represented as a complete dependency graph.

Gemini API usage is subject to the configured project's model availability and quota.

Future Improvements

Planned improvements include:

Code-Aware Retrieval

Improve chunking and indexing to understand individual:

Classes

Functions

Methods

Imports

Modules

Line-Level Citations

Provide more precise sources such as:

src/auth.py
Class: AuthManager
Method: validate_token
Lines: 42-68

Repository Architecture Analysis

Automatically identify:

Major modules

Services

Utilities

Entry points

Configuration

Important relationships

Dependency Graphs

Build relationships between files, modules, classes, and functions to better understand application flow.

Incremental Indexing

Detect changed, new, and deleted files and update only the affected repository chunks.

Improved Code Navigation

Add features such as:

File tree

Syntax-highlighted source viewer

Clickable source references

Function and class navigation

GitHub History Analysis

Future versions could analyze commits, pull requests, and changed files to understand how a repository evolves.

Production Deployment

The application can eventually be deployed as a hosted service with persistent storage, authentication, monitoring, and improved scalability.

Security

Never commit API keys or tokens to the repository.

Keep the following files and directories local:

.env
.venv/
.chroma/
chroma/

Use environment variables for credentials.

License

RepoMind is licensed under the MIT License.

Author

RepoMind is an AI-powered software repository analysis project built using Python, Streamlit, GitHub APIs, Sentence Transformers, ChromaDB, and Google Gemini.