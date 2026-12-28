# University Smart Queue Management System

A Python Tkinter desktop prototype for managing student queues in a university environment.

## Run
1. Install Python 3.9 or newer.
2. Ensure Tkinter is included (it is included with most standard Windows Python installers).
3. Open Command Prompt in this folder.
4. Run: `python smart_queue.py`

The app creates `smart_queue.db` automatically in the same folder. No internet connection or external Python packages are required.

## Prototype functions
- Register a student and generate a unique daily ticket number.
- Select a service department.
- Call the next waiting student.
- Mark a selected ticket as completed.
- Filter the queue by department.
- View live waiting, serving and completed-today counters.
- Export queue records to CSV.

## Important scope notes
This is an educational prototype, not a production university system. It has no login, networked multi-counter support, SMS notifications, or integration with student records. Use fictional data in demonstrations. A production version should add role-based access, backups, access logs, secure authentication, retention rules and university IT approval.

## Project files
- `smart_queue.py` — desktop application source
- `Project_Proposal.docx` — academic proposal
- `Presentation.pptx` — project presentation
- `TEST_PLAN.md` — manual test checklist
