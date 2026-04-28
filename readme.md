# Meta Agent – CX Phone Agent Generator

> **Assessment Submission** | Prompt Engineer / AI Solutions Engineer  
> Powered by **Groq (LLaMA-3 70B)** — fast, free, and production-ready.

---

## What This Does

This project implements a **Meta Agent** that takes a plain-English description of a desired
customer-experience phone bot and produces a complete, deployable agent configuration — including
conversation flow, voice settings, persona, and fully-defined API function calls.

**Example input:**
```
Create a support bot for appointment booking. It should greet, ask for name and date,
and confirm availability via an API.
```

**Output:** A structured JSON config with system prompt, conversation steps, voice parameters,
and callable function definitions — ready for platforms like VoiceOwl, Twilio, or any custom
voice dialer.

---

## Project Structure

```
meta_agent_project/
│
├── main.py                        ← CLI entry point (run this)
├── requirements.txt               ← All dependencies
├── .env.example                   ← Copy → .env and add your API key
│
├── config/
│   └── settings.py                ← Environment config loader
│
├── agents/
│   ├── models.py                  ← Pydantic data models (CXAgentConfig, etc.)
│   ├── meta_agent.py              ← Orchestrator – top-level Meta Agent
│   ├── agent_creator.py           ← Sub-Agent 1: designs conversation structure
│   └── function_creator.py        ← Sub-Agent 2: defines API functions
│
├── functions/
│   └── executor.py                ← Executes generated functions (mock or live)
│
├── api/
│   └── server.py                  ← Optional FastAPI REST server
│
├── examples/
│   └── example_appointment_bot.py ← Full worked example from the assessment brief
│
├── output/                        ← Generated agent JSON files are saved here
│
└── ARCHITECTURE.md                ← System architecture sketch
```

---

## Prerequisites

- **Python 3.10 or higher**
- A free **Groq API key** from [https://console.groq.com](https://console.groq.com)
  (sign up is free, no credit card required)

---

## Setup & Installation (Step-by-Step)

### Step 1 – Open the project in VS Code

Open VS Code, then:
```
File → Open Folder → select the  meta_agent_project  folder
```

Open the integrated terminal:  `View → Terminal`  (or press **Ctrl + `**)

---

### Step 2 – Create a virtual environment

```bash
python -m venv venv
```

Activate it:

- **Windows:**
  ```bash
  venv\Scripts\activate
  ```
- **macOS / Linux:**
  ```bash
  source venv/bin/activate
  ```

You should see `(venv)` appear at the start of your terminal prompt.

---

### Step 3 – Install dependencies

```bash
pip install -r requirements.txt
```

This installs: `groq`, `pydantic`, `rich`, `fastapi`, `uvicorn`, `httpx`, `python-dotenv`.

---

### Step 4 – Configure your Groq API key

Copy the example environment file:

```bash
# Windows
copy .env.example .env

# macOS / Linux
cp .env.example .env
```

Open `.env` in VS Code and replace the placeholder with your real key:

```
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

> **Where to get the key:** Log in at [https://console.groq.com](https://console.groq.com) →
> API Keys → Create API Key → copy it.

---

## Running the Project

### Option A – Interactive mode (recommended for demos)

```bash
python main.py
```

The terminal will prompt you to type a request. Try:

```
Create a pizza ordering bot that asks for size, toppings and delivery address
```

```
Build an outbound sales agent for a SaaS product that handles objections
```

```
Create a bank account balance inquiry bot that verifies identity via OTP
```

Type `exit` to quit.

---

### Option B – Run the built-in example (from the assessment brief)

```bash
python main.py --example
```

or equivalently:

```bash
python examples/example_appointment_bot.py
```

This runs the exact scenario from the assessment:
*"Create a support bot for appointment booking..."*

---

### Option C – Single request via command line flag

```bash
python main.py --request "Create a hotel check-in assistant that confirms reservation and assigns rooms"
```

---

### Option D – Start the REST API server

```bash
python main.py --server
```

The API starts at `http://localhost:8000`.
Interactive docs: `http://localhost:8000/docs`