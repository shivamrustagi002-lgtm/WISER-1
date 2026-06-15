# AI Travel Assistant 🌍

A terminal-based AI travel assistant that generates structured trip briefs and detailed day-by-day itineraries using Groq and Llama 3.3 70B.

## Features
- **Structured Briefs**: Automatically extracts destination, duration, travelers, budget, and interests from plain English.
- **Detailed Itineraries**: Generates morning, afternoon, and evening blocks for each day.
- **Robust Parsing**: Includes automatic retry logic for AI-generated JSON.
- **Clean Terminal UI**: Human-readable formatting with clear section headings.

## Project Structure
- `schemas/`: Pydantic models for data validation.
- `prompts/`: System prompts for the AI model.
- `services/`: Core AI interaction logic (Groq API).
- `utils/`: Formatting utilities for terminal output.
- `main.py`: Main application entry point.

## Setup

1. **Create a Virtual Environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\activate
   ```

2. **Install Dependencies**:
   ```bash
   pip install groq python-dotenv pydantic
   ```

3. **Configure API Key**:
   Create a `.env` file in the root directory and add your Groq API key:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```

## Usage
Run the application with:
```bash
python main.py
```

Follow the prompts to describe your trip, and let the AI handle the rest!
