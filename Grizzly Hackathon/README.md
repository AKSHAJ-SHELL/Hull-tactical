# AI Agent: Task Scheduling & Habit Management System

An autonomous AI agent system for intelligent task scheduling and habit management with reasoning, decision-making, and explainable AI capabilities.

## Features

- **AI-Powered Task Prioritization**: Intelligent scoring algorithm considering deadlines, importance, effort, and overdue status
- **Semantic Task Grouping**: Automatically groups similar tasks (emails, errands, coding, etc.) for efficiency
- **Intelligent Scheduling**: Optimizes task placement in calendar slots with break management
- **Habit Management**: Sentiment analysis and adaptive habit tracking with motivational messages
- **Gemini API Integration**: Uses Gemini API for schedule optimization with intelligent fallback
- **Explainable AI**: All decisions include reasoning and justification

## Installation

```bash
pip install -r requirements.txt
```

## Configuration

### Step 1: Get Your Gemini API Key

1. Go to [Google AI Studio](https://aistudio.google.com/)
2. Sign in with your Google account
3. Click "Get API Key"
4. Create or select a Google Cloud project
5. Copy your API key

### Step 2: Create `.env` File

Create a `.env` file in the project root (see `.env.example` for template):

```env
GEMINI_API_KEY=your_actual_gemini_api_key_here
SENTIMENT_API_ENDPOINT=https://api.sentiment.example/v1/analyze
SENTIMENT_API_KEY=your_sentiment_api_key_here
TIMEZONE=America/Los_Angeles
```

**Important**: Add `.env` to your `.gitignore` to keep your API keys secure!

## Usage

### CLI

```bash
python main.py input.json
```

Or with stdin:

```bash
cat input.json | python main.py
```

### API Server

```bash
python -m src.api.main
```

Or using uvicorn:

```bash
uvicorn src.api.main:app --reload
```

Then POST to `/schedule`:

```bash
curl -X POST http://localhost:8000/schedule \
  -H "Content-Type: application/json" \
  -d @input.json
```

## Input Format

```json
{
  "tasks": [
    {
      "task_id": "t1",
      "description": "Finish project report",
      "duration_minutes": 60,
      "deadline_iso": "2025-11-22T17:00:00-08:00",
      "importance": 90
    }
  ],
  "calendar_free": [
    {
      "start_iso": "2025-11-22T08:00:00-08:00",
      "end_iso": "2025-11-22T12:00:00-08:00"
    }
  ],
  "habits": [
    {
      "habit_id": "h1",
      "name": "Daily 20-min coding",
      "duration_minutes": 20,
      "end_goal": "Ship code weekly",
      "importance_statement": "Helps me practice problem solving and get features shipped."
    }
  ],
  "timezone": "America/Los_Angeles"
}
```

## Output Format

The system returns structured JSON with:
- `features`: AI agent feature definitions
- `schedule`: Scheduled tasks with priorities, justifications, and quick actions
- `habits`: Processed habits with sentiment analysis and motivational messages
- `gemini_api_call`: API call information
- `feature_suggestions`: Future enhancement suggestions
- `cursor_prompt`: Action-oriented next step recommendation

## Architecture

- **Prioritization Agent**: Calculates priority scores using deadline, importance, effort factors
- **Grouping Agent**: Semantic analysis for task categorization
- **Scheduling Agent**: Intelligent calendar optimization with break management
- **Habit Agent**: Sentiment analysis and adaptive habit management
- **Gemini Client**: Primary AI reasoning engine with fallback
- **Output Formatter**: Formats agent reasoning into strict JSON structure

## License

MIT

