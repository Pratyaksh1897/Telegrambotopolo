# Telegram Quiz Bot

## Overview

This is a Telegram bot that parses multiple-choice questions (MCQs) from text or file uploads and delivers them as interactive quiz polls. The bot supports both English and Hindi languages, allowing users to submit questions in either format and receive them as native Telegram quiz polls with correct answers and explanations.

The bot provides two quiz delivery modes: bulk mode (all questions sent at once) and sequential mode (one question at a time with navigation controls).

## Recent Changes

**October 3, 2025**: Initial deployment on Replit
- Set up project structure with main.py, config.py, utils/parser.py
- Configured bot token via TELEGRAM_BOT_TOKEN environment variable for security
- Fixed critical bug in sequential quiz flow: refactored send_next() to use update.effective_user and update.effective_chat instead of update.message, enabling callback query handlers to work properly when users click the "Next" button

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Application Structure

**Monolithic Bot Architecture**: The application follows a simple, single-process architecture using the python-telegram-bot library's polling mechanism. The main application loop runs continuously, listening for Telegram updates and dispatching them to appropriate handlers.

**Stateful User Session Management**: User quiz data is stored in an in-memory dictionary (`user_questions`) keyed by Telegram user ID. This approach was chosen for simplicity but means quiz data is ephemeral and lost on bot restart. This is acceptable for the current use case where quizzes are typically consumed immediately after loading.

**Handler-Based Event Processing**: The bot uses a command/message handler pattern where different user interactions (commands, text messages, file uploads) are routed to specific handler functions. This provides clear separation of concerns and makes the codebase easy to extend with new commands.

### Question Parsing System

**Regex-Based Text Parser**: The `parse_questions` function uses regular expressions to split raw text into individual question blocks. This pattern-matching approach handles both structured English formats (Q1., Q2.) and Hindi formats (प्रश्न 1).

**Flexible Format Support**: The parser accommodates multiple answer notation styles:
- English: A), B), C), D) and "Answer: A" format
- Hindi: क), ख), ग), घ) with "उत्तर:" prefix
- Option delimiters: both ")" and "।" (Hindi purna viram)

This dual-language support was implemented to serve both English and Hindi-speaking user bases without requiring separate parsing logic.

**Error Tolerance**: Individual question parsing errors are caught and logged but don't halt the entire parsing process, allowing partially valid input to still generate usable quizzes.

### Message Flow Architecture

**Three Input Channels**:
1. Direct text messages → `handle_text()` → parser
2. File uploads (.txt) → `handle_file()` → download → parser
3. Commands → specific command handlers

**Two Output Modes**:
1. Bulk mode (`/bulkquiz`) - Iterates through all questions and sends them sequentially with 1.5 second delays
2. Sequential mode (`/nextquiz`) - Delivers questions one-at-a-time with inline "Next" button navigation, using callback queries for progression

### Data Models

**Question Object Structure**:
```python
{
    "question": str,      # Question text
    "options": list[str], # 4 answer options
    "correct": int,       # Index of correct option (0-3)
    "explanation": str    # Explanation text
}
```

This flat dictionary structure was chosen over classes for simplicity, as the data model is straightforward and doesn't require complex behavior or validation logic.

## External Dependencies

### Telegram Bot API

**Library**: `python-telegram-bot==13.15`
- Provides high-level Python interface to Telegram Bot API
- Handles webhook/polling, message routing, and API communication
- Version 13.15 chosen for stability (note: this is an older version; v20+ has breaking changes)

**Authentication**: Bot token stored in environment variable `TELEGRAM_BOT_TOKEN` for security.

**Key Features Used**:
- Poll/Quiz API for creating interactive quizzes
- File download API for processing .txt uploads
- Command handlers for bot commands
- Message handlers for text and document processing

### Runtime Environment

**Python Runtime**: Requires Python 3.7+ (for type hints and modern string formatting).

**Environment Variables**:
- `TELEGRAM_BOT_TOKEN` - Required for bot authentication with Telegram

### Notable Absence

**No Database**: Currently uses in-memory storage, which means:
- No persistence across bot restarts
- Scalability limited to single-instance deployment
- No historical quiz data or analytics

This design choice prioritizes simplicity and quick deployment over data persistence, suitable for a lightweight quiz delivery tool where questions are consumed immediately.