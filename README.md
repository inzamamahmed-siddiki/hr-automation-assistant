# 🧑‍💼 HR Automation Assistant

**Handle HR tasks by asking in plain English.**

Onboarding one employee means adding a record, raising equipment requests, sending emails and booking a meeting. This project connects an AI assistant to HR tools through the **Model Context Protocol (MCP)**, so one request can carry out several of these steps.

Built as a guided project during a Codebasics bootcamp.

## ✨ What It Can Do

### 🚀 Onboard a new employee
The assistant adds the employee, raises laptop and ID card tickets, and emails the new hire and their manager. It asks for a date and time to schedule the intro meeting.

![Onboarding a new employee with one request](images/onboarding.png)

### 🌴 Manage leave
Check a leave balance and apply for leave in the same request.

![Checking a leave balance and applying for leave](images/leave-request.png)

## 🧰 Tools Available to the Assistant
| Area | Actions |
|---|---|
| Employees | Add an employee, look up details |
| Leave | Check balance, apply, view history |
| Tickets | Create, update status, list |
| Meetings | Schedule, view, cancel |
| Email | Send through Gmail SMTP |

The server also provides an `onboard_new_employee` prompt that lays out the onboarding steps.

## ⚙️ How It Works
```mermaid
flowchart LR
    U[User request] --> A[AI assistant<br>Claude Desktop]
    A <-->|MCP| S[HR server]
    S --> D[Employee, leave, ticket<br>and meeting managers]
    S --> E[Gmail SMTP]
```

## 🗃️ Data
The server starts with sample data for 8 fictional employees, with randomly generated leave, meeting and ticket records. Data is held in memory and resets on restart.

## 🛠️ Tech Stack
Python · MCP (FastMCP) · Pydantic · SMTP

## 🚀 Run It
You need Python 3.10 or later, [uv](https://docs.astral.sh/uv/) and Claude Desktop.

```bash
uv sync
```
Create a `.env` file with a Gmail address and [app password](https://support.google.com/accounts/answer/185833):
```
CB_EMAIL=your_email@gmail.com
CB_EMAIL_PWD=your_app_password
```
Add the server to your Claude Desktop config, then restart Claude Desktop:
```json
{
  "mcpServers": {
    "atliq-hr-assist": {
      "command": "uv",
      "args": ["--directory", "/absolute/path/to/hr-automation-assistant", "run", "server.py"]
    }
  }
}
```

## ⚠️ Known Limitations
- No database, login or access control
- Leave history fails after new leave is applied
- Newly added employees have no leave balance
- Looking up an employee without a manager returns an error
- Emails go to whichever address is given, so test with your own
