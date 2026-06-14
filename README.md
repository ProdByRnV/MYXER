# MYXER - OS-Level Multi-Tasking AI Assistant

An intelligent, OS-level artificial intelligence assistant that can understand your commands, manage multiple tasks simultaneously, remember context, and execute actions on your system autonomously.

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [How It Works](#how-it-works)
- [Architecture](#architecture)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
- [Usage Examples](#usage-examples)
- [Project Structure](#project-structure)
- [Contributing](#contributing)
- [License](#license)

## Overview

MYXER is a sophisticated AI assistant designed to operate at the OS (Operating System) level, enabling it to interact with your system directly. Unlike traditional chatbots that only provide text responses, MYXER understands your goals, reasons about how to achieve them, remembers important information, and can execute real system actions.

You can interact with MYXER using natural voice commands or text prompts—choose whichever suits your workflow best. The key philosophy behind MYXER is to create an assistant that acts as your intelligent agent—capable of planning, learning, and adapting to your needs over time.

## Features

- **🤖 AI-Powered Intelligence** - Leverages advanced language models via OpenRouter API and Gemini
- **💾 Persistent Memory** - Remembers user preferences, context, and past interactions
- **⚙️ System Integration** - Direct OS-level access for executing system commands and tasks
- **🔄 Multi-tasking** - Handles multiple operations concurrently without blocking
- **🎯 Action Execution** - Not just conversation—actually performs tasks on your system
- **⚡ Agent Autonomy** - Makes decisions and plans steps to achieve goals
- **🔧 Highly Configurable** - Customize behavior, models, and capabilities
- **🖥️ Multiple Input Methods** - Interact via voice commands or text prompts
- **🎤 Voice Control** - Speak your commands naturally for hands-free operation

## How It Works

### The Core Flow

```
Voice/Text Input → Agent → Decision → Action → System Execution → Memory Update → Response
```

Here's what happens when you give MYXER a command via voice or text:

#### 1. **Input Processing**
   - You provide a command through voice (speech recognition) or text prompt via the UI
   - The input is captured and passed to the Agent module

#### 2. **Agent Analysis**
   - The Agent receives your input along with relevant context from Memory
   - It analyzes your request using an AI model (via OpenRouter)
   - The model understands the intent behind your command

#### 3. **Decision Making**
   - The Agent decides what actions are needed to fulfill your request
   - It can break complex tasks into multiple steps
   - It determines the sequence of operations to execute

#### 4. **Action Planning**
   - Based on decisions, the Agent creates an action plan
   - Actions are pulled from the Actions module
   - Each action is a specific capability (file operations, system calls, API requests, etc.)

#### 5. **Execution**
   - The planned actions are executed on your system
   - MYXER interacts with the OS to perform real operations
   - Results of each action are captured for feedback

#### 6. **Memory Integration**
   - Important information from the interaction is stored in Memory
   - This includes: user preferences, learned behaviors, context, and action results
   - Future decisions benefit from this accumulated knowledge

#### 7. **Response Generation**
   - Results are synthesized into a natural language response
   - The UI presents this response to you
   - The cycle is ready for the next interaction

### The Multi-Tasking Aspect

MYXER can handle multiple tasks in parallel:
- While executing one action, it can prepare the next
- Different subsystems work independently without blocking
- Memory system updates don't block action execution
- User can issue new commands while others are processing

## Architecture

### Component Overview

```
┌─────────────────────────────────────────────────────┐
│                    USER INTERFACE                   │
│                   (ui.py, CLI/GUI)                  │
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────v──────────────────────────────┐
│                   MAIN ORCHESTRATOR                 │
│                    (main.py)                        │
└──────────┬──────────────────────┬───────────────────┘
           │                      │
    ┌──────v──────┐        ┌──────v──────┐
    │   AGENT     │        │   CONFIG    │
    │  (agent/)   │        │  (config/)  │
    │             │        │             │
    │ - Planning  │        │ - Settings  │
    │ - Decision  │        │ - Profiles  │
    │ - Reasoning │        │ - Params    │
    └──────┬──────┘        └─────────────┘
           │
    ┌──────v─────────────────┐
    │    OPENROUTER CLIENT   │
    │   (or_client.py)       │
    │                        │
    │ - LLM Access           │
    │ - API Handling         │
    │ - Response Streaming   │
    └──────┬─────────────────┘
           │
    ┌──────v──────────────────────────┐
    │      ACTIONS EXECUTOR           │
    │        (actions/)               │
    │                                 │
    │ - File Operations               │
    │ - System Commands               │
    │ - API Calls                     │
    │ - External Integrations         │
    └──────┬──────────────────────────┘
           │
    ┌──────v──────────────────────────┐
    │    MEMORY SYSTEM                │
    │     (memory/)                   │
    │                                 │
    │ - Short-term (current session)  │
    │ - Long-term (persistent)        │
    │ - Context Management            │
    │ - Learning & Adaptation         │
    └──────┬──────────────────────────┘
           │
           └──────> OPERATING SYSTEM
                    (File System, Processes, etc.)
```

### Key Components Explained

#### **Agent Module (`agent/`)**
The "brain" of MYXER. It:
- Receives commands from the user
- Accesses the Memory system to retrieve relevant context
- Sends prompts to the AI model via OpenRouter
- Interprets model responses and plans actions
- Orchestrates the execution flow
- Can be set to different modes (smart, controlled, agent mode)

#### **Core Module (`core/`)**
The heart of the system containing:
- Core initialization logic
- Main execution loop
- Error handling and recovery
- System monitoring
- Inter-component communication

#### **Actions Module (`actions/`)**
The "hands" of MYXER. Contains pluggable actions:
- File system operations (read, write, delete files)
- System command execution
- Web API interactions
- Database operations
- Integration with external tools
- Custom user-defined actions

Each action is isolated and can be extended without affecting others.

#### **Memory Module (`memory/`)**
The "knowledge" store. Manages three layers:
1. **Session Memory** - Current conversation context (temporary)
2. **User Memory** - Preferences and learned behaviors (persistent)
3. **System Memory** - Configuration and system state (persistent)

Memory enables MYXER to:
- Remember who you are and your preferences
- Learn from past interactions
- Avoid repeating mistakes
- Build better decisions over time

#### **Configuration Module (`config/`)**
Manages all settings:
- API keys and credentials
- Model selection and parameters
- Action availability
- Memory storage locations
- UI preferences
- System-level configurations

#### **OpenRouter Client (`or_client.py`)**
Bridge to AI models:
- Handles authentication with OpenRouter
- Sends prompts to various LLMs
- Manages streaming responses
- Handles rate limiting and errors
- Supports multiple model selection

#### **UI Module (`ui.py`)**
The interface layer:
- Voice input for hands-free commands with speech recognition
- Text input via command prompts
- CLI for command-line interaction
- Real-time feedback and status updates
- Displays agent thinking process
- Shows action execution results
- Voice output for responses (text-to-speech capability)

## Installation

### Prerequisites
- Python 3.8 or higher
- Gemini API key (from Google AI Studio)
- OpenRouter API key

### Steps

1. **Clone the repository**
```bash
git clone https://github.com/ProdByRnV/MYXER.git
cd MYXER
```

2. **Create a virtual environment** (optional but recommended)
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Setup and install dependencies**
```bash
py setup.py
```
This command automatically installs all required dependencies for you.

4. **Get your API Keys**

   **Gemini API Key:**
   - Go to [Google AI Studio](https://aistudio.google.com/app/apikey)
   - Click "Create API Key"
   - Copy your API key

   **OpenRouter API Key:**
   - Visit [OpenRouter.ai](https://openrouter.ai/)
   - Sign up or log in
   - Go to your [API Keys page](https://openrouter.ai/keys)
   - Create a new API key
   - Copy it

## Quick Start

### Running MYXER

```bash
py main.py
```

**On first run:**
- MYXER will prompt you for your Gemini API Key
- Enter your key (it will be securely stored)
- MYXER will then ask for your OpenRouter API Key
- Enter that as well
- Once configured, the application starts and you can begin using it

**On subsequent runs:**
- MYXER uses your saved API keys
- The application starts directly in the UI

### Basic Usage

#### Text-Based Commands

You'll see a prompt where you can type commands:

```
MYXER> What files do I have in my documents folder?
```

MYXER will:
1. Understand your intent
2. Execute file system operations
3. Return results: "You have 42 files in Documents, including..."

#### Voice Commands

Alternatively, you can use voice control:

```
MYXER> [Listening...]
[You speak]: "What files do I have in my documents folder?"
```

MYXER will:
1. Convert your speech to text
2. Understand your intent
3. Execute file system operations
4. Respond with audio output and display results

### Interactive Session Example

```
MYXER> Set a reminder for my meeting tomorrow at 2 PM
Response: I've created a reminder for your meeting tomorrow at 2 PM. 
I'll alert you at 1:45 PM as a heads up.

MYXER> What are my reminders for this week?
Response: You have 3 reminders scheduled:
- Meeting tomorrow at 2 PM
- [Other reminders...]

MYXER> Cancel the first one
Response: I've removed your meeting reminder.
```

Notice how MYXER remembers context across commands—it knows what "the first one" refers to from the previous response.

## Configuration

### API Keys

API keys are securely stored after you provide them during the first run. To update or change your API keys:

```bash
py main.py
```

If you want to reconfigure, you can delete the stored credentials from config/api_keys.json and run the application again to be prompted for new keys.


### Key Configuration Options

- **LLM Model**: Choose which AI model powers MYXER
- **Agent Mode**: 
  - `smart` - AI decides the best approach
  - `controlled` - Follows predefined rules
  - `agent` - Full autonomous planning
- **Memory Settings**: Control how long information is retained
- **Action Permissions**: Enable/disable specific action types

## Usage Examples

### Example 1: Task Automation
```
MYXER> Create a backup of my important documents
```
MYXER will:
- Identify your important documents
- Create a backup folder with timestamp
- Copy files with metadata preservation
- Store this action in memory to repeat periodically

### Example 2: Information Synthesis
```
MYXER> Summarize my emails from the past week
```
MYXER will:
- Access your email system
- Retrieve emails from the past week
- Summarize key information
- Present a concise overview

### Example 3: Multi-Step Problem Solving
```
MYXER> I need to reorganize my photo library by date and size
```
MYXER will plan and execute:
1. Scan all photos
2. Extract metadata (date taken)
3. Create folder structure by year/month
4. Move files to appropriate folders
5. Create size-based subfolders within months
6. Generate a report of the reorganization

### Example 4: Context-Aware Assistance
```
MYXER> What's my calendar looking like this week?
Response: You have 5 events scheduled...

MYXER> Can you move that conference to next week?
```
MYXER understands "that conference" from the previous context without needing explicit reference.

## Project Structure

```
MYXER/
├── main.py
├── or_client.py
├── ui.py
├── setup.py
├── requirements.txt
│
├── core/
│   └── prompt.txt
│
├── agent/
│   ├── error_handler.py
│   ├── task_queue.py
│   ├── planner.py
│   └── executor.py
│
├── actions/
│   ├── browser_control.py
│   ├── code_helper.py
│   ├── computer_control.py
│   ├── computer_settings.py
│   ├── desktop.py
│   ├── dev_agent.py
│   ├── file_controller.py
│   ├── file_processor.py
│   ├── flight_finder.py
│   ├── game_updater.py
│   ├── open_app.py
│   ├── reminder.py
│   ├── screen_processor.py
│   ├── send_message.py
│   ├── weather_report.py
│   ├── web_search.py
│   └── youtube_video.py
│
├── memory/
│   ├── __init__.py
│   ├── memory_manager.py
│   └── config_manager.py
│
└── config/
    ├── __init__.py
    └── api_keys.json

```

## How Data Flows Through the System

1. **User inputs command** → UI captures it
2. **Main orchestrator** → Routes to Agent
3. **Agent queries Memory** → Gets relevant context
4. **Agent calls OpenRouter** → Gets AI decision
5. **Agent interprets response** → Determines actions needed
6. **Actions executor** → Runs required operations
7. **Results returned** → Formatted and presented
8. **Memory updated** → Stores interaction and results
9. **Response to user** → Via UI

This circular flow continues, with each iteration improving MYXER's understanding and capabilities.

## Development & Contributing

I welcome contributions! Areas for improvement:

- New action types (integrations)
- Memory optimization
- Agent reasoning improvements
- UI enhancements
- Performance optimization
- Documentation

### To Contribute:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## Troubleshooting

**Q: MYXER doesn't respond to commands**
- Check API key configuration
- Verify OpenRouter API is accessible
- Check network connectivity

**Q: Actions aren't executing**
- Verify action permissions in config
- Check system permissions for required operations
- Review logs for error details

**Q: Memory seems inconsistent**
- Clear memory cache: `python main.py --reset-memory`
- Check memory database integrity
- Review memory retention settings

## Future Roadmap

- 🌐 Extended API integrations
- 🤝 Multi-user support
- 🧠 Advanced machine learning integration
- 🔐 Enhanced security features

## Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check existing documentation
- Review the troubleshooting section

## Acknowledgments

Built with:
- OpenRouter API for AI model access
- Python ecosystem tools
- Community feedback and contributions

---

**MYXER** - Making your digital life smarter, one task at a time. 🚀
