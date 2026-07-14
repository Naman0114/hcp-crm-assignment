# Project Information

## Project Overview
This project is an AI-first HCP CRM prototype designed to help sales or medical affairs teams log interactions with healthcare professionals and receive AI-assisted follow-up suggestions.

## Core Features
- Structured interaction form for recording HCP details, specialty, product, notes, and next action
- Conversational assistant mode for quick follow-up suggestions and action planning
- FastAPI backend for storing interaction records and handling chat requests
- Redux-based frontend state management for the interaction form and conversation flow
- Local SQLite persistence for interaction history

## Tech Stack
- Frontend: React, Vite, Redux Toolkit, Axios
- Backend: FastAPI, SQLAlchemy, Pydantic
- Data: SQLite

## Project Structure
- frontend/: React application
  - src/App.jsx: main app container and page layout
  - src/components/: reusable UI components for form and chat interfaces
  - src/store/: Redux state and actions
- backend/: FastAPI backend service
  - main.py: API routes for health check, interaction storage, and chat responses
  - database.py: database setup and ORM models
  - agent.py: sales-oriented assistant tool selection logic
- data/: workspace for datasets or supporting assets
- README.md: local run instructions

## Suggested Demo Flow
1. Open the app and switch to Form mode.
2. Fill in HCP details and save the interaction.
3. Switch to Chat mode.
4. Use quick actions or a custom prompt to trigger AI-style follow-up suggestions.
