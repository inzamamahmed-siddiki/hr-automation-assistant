import os
from datetime import datetime
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from hrms import *
from emails import EmailSender
from utils import seed_services
from typing import List, Dict, Optional

# load environment variables
_ = load_dotenv()

# email configuration
emailer = EmailSender(
    smtp_server = "smtp.gmail.com",
    port = 587,
    username = os.getenv("CB_EMAIL"),
    password = os.getenv("CB_EMAIL_PWD"),
    use_tls = True
)

# create mcp server instance
mcp =  FastMCP("atliq-hr-assist")

# hr system managers (core modules)
employee_manager = EmployeeManager()
leave_manager = LeaveManager()
ticket_manager = TicketManager()
meeting_manager = MeetingManager()

# initialize system with sample data
seed_services(employee_manager, leave_manager, meeting_manager, ticket_manager)


# mcp tool: adds a new employee to the hr system
@mcp.tool()
def add_employee(emp_name: str, manager_id: str, email: str) -> str:
    """
    Add a new employee to the HRMS system.
    :param emp_name: Employee name
    :param manager_id: Manager ID (optional)
    :return: Confirmation message
    """
    emp = EmployeeCreate(
        emp_id = employee_manager.get_next_emp_id(),
        name = emp_name,
        manager_id = manager_id,
        email = email
    )
    employee_manager.add_employee(emp)
    return f"Employee {emp_name} added successfully"

# mcp tool: retrieves employee details using name search
@mcp.tool()
def get_employee_details(name: str) -> Dict[str, str]:
    """
    Get employee details by name.
    :param name: Name of the employee
    :return: Employee ID and manager ID
    """
    matches = employee_manager.search_employee_by_name(name)
    
    # no match found handling
    if len(matches) == 0:
        raise ValueError(f"No employees found matching '{name}'.")
    
    emp_id = matches[0]

    return employee_manager.get_employee_details(emp_id)


# mcp tool: sends email to one or more recipients
@mcp.tool()
def send_email(to_emails: List[str], subject: str, body: str, html: bool = False):
    """
    Send email to one or more recipients.
    :param to_emails: recipient email list
    :param subject: email subject
    :param body: email content
    :param html: flag to send html email
    :return: success message
    """
    emailer.send_email(
        subject = subject,
        body = body,
        to_emails = to_emails,
        from_email = emailer.username,
        html = html
    )
    return "Email Sent Successfully"


# mcp tool: creates a new ticket for employee requests
@mcp.tool()
def create_ticket(emp_id: str, item: str, reason: str) -> str:
    """
    Create a ticket for buying required items for an employee.
    :param emp_id: Employee ID
    :param item: Item requested (Laptop, ID Card, etc.)
    :param reason: Reason for the request
    :return: Confirmation message
    """
    ticket_req = TicketCreate(
        emp_id = emp_id,
        item = item,
        reason = reason
    )
    return ticket_manager.create_ticket(ticket_req)

# mcp tool: updates status of an existing ticket
@mcp.tool()
def update_ticket_status(ticket_id: str, status: str) -> str:
    """
    Update the status of a ticket.
    :param ticket_id: Ticket ID
    :param status: New status of the ticket
    :return: Confirmation message
    """
    ticket_status_update = TicketStatusUpdate(status = status)
    return ticket_manager.update_ticket_status(ticket_status_update, ticket_id)

# mcp tool: lists tickets for an employee with optional filtering
@mcp.tool()
def list_tickets(employee_id: str, status: Optional[str] = None) -> str:
    """
    List tickets for an employee with optional status filter.
    :param employee_id: Employee ID
    :param status: Ticket status (optional)
    :return: List of tickets
    """
    return ticket_manager.list_tickets(
        employee_id = employee_id,
        status = status
    )


# mcp tool: schedules a meeting for an employee
@mcp.tool()
def schedule_meeting(employee_id: str, meeting_datetime: datetime, topic: str) -> str:
    """
    Schedule a meeting for an employee.
    :param employee_id: Employee ID
    :param meeting_datetime: Date and time of the meeting in python datetime format
    :param topic: Topic of the meeting
    :return: Confirmation message
    """
    meeting_req = MeetingCreate(
        emp_id = employee_id,
        meeting_dt = meeting_datetime,
        topic = topic
    )
    return meeting_manager.schedule_meeting(meeting_req)

# mcp tool: fetches all meetings of an employee
@mcp.tool()
def get_meetings(employee_id: str) -> str:
    """
    Get the list of meetings scheduled for an employee.
    :param employee_id: Employee ID
    :return: List of meetings
    """
    return meeting_manager.get_meetings(employee_id)

# mcp tool: cancels a scheduled meeting
@mcp.tool()
def cancel_meeting(employee_id: str, meeting_datetime: datetime, topic: str) -> str:
    """
    Cancel a scheduled meeting for an employee.
    :param employee_id: Employee ID
    :param meeting_datetime: Date and time of the meeting in python datetime format
    :param topic: Topic of the meeting (optional)
    :return: Confirmation message
    """
    meeting_req = MeetingCancelRequest(
        emp_id = employee_id,
        meeting_dt = meeting_datetime,
        topic = topic
    )
    return meeting_manager.cancel_meeting(meeting_req)


# mcp tool: fetches employee's current leave balance
@mcp.tool()
def get_employee_leave_balance(emp_id: str) -> str:
    """
    Get the leave balance of an employee.
    :param emp_id: Employee ID
    :return: Leave balance message
    """
    return leave_manager.get_leave_balance(emp_id)

# mcp tool: applies leave for an employee
@mcp.tool()
def apply_leave(emp_id: str, leave_dates: List[str]) -> str:
    """
    Apply for leave for an employee.
    :param emp_id: Employee ID
    :param leave_dates: List of leave dates
    :return: Leave application status message
    """
    req = LeaveApplyRequest(
        emp_id = emp_id,
        leave_dates = leave_dates
    )
    return leave_manager.apply_leave(req)

# mcp tool: retrieves leave history of an employee
@mcp.tool()
def get_leave_history(emp_id: str) -> str:
    """
    Get the leave history of an employee.
    :param emp_id: Employee ID
    :return: Leave history message
    """
    return leave_manager.get_leave_history(emp_id) 


# mcp prompt: defines onboarding workflow for a new employee
@mcp.prompt("onboard_new_employee")
def onboard_new_employee(employee_name: str, manager_name: str):
    return f"""
    Onboard a new employee with the following details:
    - Name: {employee_name}
    - Manager Name: {manager_name}

    Steps to follow:
    - Add the employee to the HRMS system.
    - Send a welcome email to the employee with their login credentials. (Format: employee_name@atliq.com)
    - Notify the manager about the new employee's onboarding.
    - Raise tickets for a new laptop, id card, and other necessary equipment.
    - Schedule an introductory meeting between the employee and the manager.
    """


# entry point: starts the mcp server and connects with client (claude desktop)
if __name__ == "__main__":
    mcp.run(transport = "stdio")