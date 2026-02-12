"""
Multilingual College Assistant - Main CLI Interface.

This is the main entry point for the Multilingual College Assistant.
It provides a command-line interface where users can ask questions in
English, Telugu, or Hindi about college information.

Usage:
    python main.py

The assistant will run in a loop, accepting user input until the user types 'exit'.
"""

import json
import sys
from pathlib import Path
from sarvam_api import get_llm_response


def load_knowledge_base(kb_path: str = "knowledge_base.json") -> dict:
    """
    Load the college knowledge base from JSON file.
    
    Args:
        kb_path (str): Path to the knowledge_base.json file.
    
    Returns:
        dict: The loaded knowledge base.
    
    Raises:
        FileNotFoundError: If the knowledge_base.json file is not found.
        json.JSONDecodeError: If the JSON file is malformed.
    """
    try:
        with open(kb_path, "r", encoding="utf-8") as f:
            knowledge_base = json.load(f)
        return knowledge_base
    except FileNotFoundError:
        print(f"Error: Knowledge base file '{kb_path}' not found.")
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"Error: Failed to parse '{kb_path}'. Please ensure it's valid JSON.")
        sys.exit(1)


def convert_kb_to_context(knowledge_base: dict) -> str:
    """
    Convert knowledge base dictionary to a formatted context string.
    
    This function transforms the structured knowledge base into a readable
    text format that can be passed to the LLM as context.
    
    Args:
        knowledge_base (dict): The knowledge base dictionary.
    
    Returns:
        str: Formatted context string for the LLM.
    """
    context_lines = []
    
    # Add college basic information
    if "college_name" in knowledge_base:
        context_lines.append(f"College Name: {knowledge_base['college_name']}")
    if "college_location" in knowledge_base:
        context_lines.append(f"Location: {knowledge_base['college_location']}")
    if "college_timing" in knowledge_base:
        context_lines.append(f"College Timings: {knowledge_base['college_timing']}")
    if "college_email" in knowledge_base:
        context_lines.append(f"Email: {knowledge_base['college_email']}")
    if "college_phone" in knowledge_base:
        context_lines.append(f"Phone: {knowledge_base['college_phone']}")
    
    context_lines.append("\n--- HEAD OF DEPARTMENTS ---")
    if "hod_name" in knowledge_base:
        for dept, name in knowledge_base["hod_name"].items():
            email = knowledge_base.get("hod_email", {}).get(dept, "Not provided")
            context_lines.append(f"{dept.upper()}: {name} ({email})")
    
    context_lines.append("\n--- LIBRARY INFORMATION ---")
    if "library_hours" in knowledge_base:
        lib = knowledge_base["library_hours"]
        context_lines.append(f"Weekday Hours: {lib.get('monday_friday', 'Not provided')}")
        context_lines.append(f"Saturday: {lib.get('saturday', 'Not provided')}")
        context_lines.append(f"Book Issue Limit: {lib.get('book_issue_limit', 'Not provided')}")
        context_lines.append(f"Issue Duration: {lib.get('book_issue_duration_days', 'Not provided')} days")
        context_lines.append(f"Email: {lib.get('library_email', 'Not provided')}")
    
    context_lines.append("\n--- EXAMINATION DATES ---")
    if "exam_dates" in knowledge_base:
        exams = knowledge_base["exam_dates"]
        for exam_type, details in exams.items():
            context_lines.append(
                f"{exam_type.replace('_', ' ').title()}: "
                f"{details.get('start_date', 'TBD')} to {details.get('end_date', 'TBD')}"
            )
    
    context_lines.append("\n--- TIMETABLE ---")
    if "timetable" in knowledge_base:
        for course, schedule in knowledge_base["timetable"].items():
            context_lines.append(f"{course}: Classes from 9AM-5PM with breaks as per schedule")
    
    context_lines.append("\n--- IMPORTANT DATES (Current Semester) ---")
    if "important_dates" in knowledge_base:
        dates = knowledge_base["important_dates"]
        for event, date in dates.items():
            context_lines.append(f"{event.replace('_', ' ').title()}: {date}")
    
    context_lines.append("\n--- FEE STRUCTURE ---")
    if "fees" in knowledge_base:
        fees = knowledge_base["fees"]
        for fee_type, amount in fees.items():
            context_lines.append(f"{fee_type.replace('_', ' ').title()}: {amount}")
    
    context_lines.append("\n--- PLACEMENT INFORMATION ---")
    if "placement_information" in knowledge_base:
        placement = knowledge_base["placement_information"]
        context_lines.append(f"Average Package: {placement.get('average_package', 'Not provided')}")
        context_lines.append(f"Highest Package: {placement.get('highest_package', 'Not provided')}")
        companies = placement.get('companies', [])
        context_lines.append(f"Recruiting Companies: {', '.join(companies)}")
    
    context_lines.append("\n--- CONTACT INFORMATION ---")
    if "contact_details" in knowledge_base:
        contacts = knowledge_base["contact_details"]
        for dept, phone in contacts.items():
            context_lines.append(f"{dept.replace('_', ' ').title()}: {phone}")
    
    context_lines.append("\n--- HOSTEL INFORMATION ---")
    if "hostel_information" in knowledge_base:
        hostel = knowledge_base["hostel_information"]
        context_lines.append(f"Boys Hostel: {hostel.get('boys_hostel', 'Not provided')}")
        context_lines.append(f"Girls Hostel: {hostel.get('girls_hostel', 'Not provided')}")
    
    return "\n".join(context_lines)


def print_welcome_message():
    """Print welcome message with instructions."""
    print("\n" + "="*70)
    print("🎓  MULTILINGUAL COLLEGE ASSISTANT")
    print("="*70)
    print("\nWelcome! I'm your college assistant.")
    print("I can answer questions about college information in:")
    print("  • English")
    print("  • Telugu (తెలుగు)")
    print("  • Hindi (हिंदी)")
    print("\nType 'exit' to quit the assistant.")
    print("-"*70 + "\n")


def print_exit_message():
    """Print farewell message."""
    print("\n" + "="*70)
    print("Thank you for using the College Assistant!")
    print("="*70 + "\n")


def main():
    """
    Main function to run the College Assistant CLI.
    
    This function:
    1. Loads the knowledge base
    2. Converts it to context
    3. Runs a loop accepting user input
    4. Calls the LLM for each query
    5. Prints responses
    6. Exits when user types 'exit'
    """
    
    # Load knowledge base
    print("Loading college knowledge base...")
    knowledge_base = load_knowledge_base()
    print("Knowledge base loaded successfully!\n")
    
    # Convert to context
    context = convert_kb_to_context(knowledge_base)
    
    # Print welcome message
    print_welcome_message()
    
    # Main loop
    while True:
        try:
            # Get user input
            user_input = input("You: ").strip()
            
            # Check for exit command
            if user_input.lower() in ["exit", "quit", "bye"]:
                print_exit_message()
                break
            
            # Skip empty inputs
            if not user_input:
                print("Please enter a question.\n")
                continue
            
            # Get response from LLM
            print("\nAssistant: ", end="", flush=True)
            response = get_llm_response(user_input, context)
            
            if response:
                print(response)
            else:
                print("I encountered an error while processing your question. Please try again.")
            
            print()  # Add blank line for readability
            
        except KeyboardInterrupt:
            # Handle Ctrl+C gracefully
            print_exit_message()
            break
        except Exception as e:
            print(f"\nError: An unexpected error occurred: {str(e)}")
            print("Please try again.\n")


if __name__ == "__main__":
    main()
