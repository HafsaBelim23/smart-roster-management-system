

\# Smart Roster Management System



A browser-based workforce roster management application designed to automate monthly employee scheduling across multiple brands, processes, and teams.



The system generates employee rosters while considering employee availability, weekly offs, approved leaves, public holidays, comp-offs, process operating days, and minimum staffing requirements.



\## Features



\- \*\*Automated roster generation:\*\* Generate monthly employee schedules based on availability and staffing requirements.

\- \*\*Multi-brand and multi-process support:\*\* Manage employee assignments across different brands and business processes.

\- \*\*Employee availability management:\*\* Account for weekly offs, approved leaves, public holidays, and used comp-offs.

\- \*\*Workload balancing:\*\* Prioritize employees with lower scheduled workloads.

\- \*\*Employee preferences:\*\* Consider preferred and avoided working days during scheduling.

\- \*\*Conflict detection:\*\* Identify double bookings, leave conflicts, weekly-off violations, holiday conflicts, and staffing shortages.

\- \*\*Manual roster editing:\*\* Reassign employees to shifts while checking their eligibility.

\- \*\*Roster filtering:\*\* View schedules by brand, process, employee, and pod.

\- \*\*Roster dashboard:\*\* View workforce and scheduling statistics.



\## Tech Stack



\### Backend

\- Python

\- FastAPI

\- SQLAlchemy

\- PostgreSQL

\- Pydantic



\### Frontend

\- React.js

\- Vite

\- JavaScript

\- CSS



\### Development Tools

\- Git and GitHub

\- Swagger UI for API testing



\## System Architecture



The application follows a frontend-backend architecture.



1\. The React frontend provides the dashboard, roster views, filters, and editing interface.

2\. The frontend communicates with the FastAPI backend through REST APIs.

3\. The backend processes scheduling requests and applies business rules.

4\. SQLAlchemy handles database operations with PostgreSQL.

5\. The roster generator creates schedules, while the validator checks for scheduling conflicts.



\## Scheduling Logic



The roster generation process follows these steps:



1\. Retrieve active employees and their process assignments.

2\. Iterate through the dates in the selected month.

3\. Check whether each process operates on the given day.

4\. Check public holiday rules and minimum staffing requirements.

5\. Identify employees who are available for the date.

6\. Exclude employees with weekly offs, approved leaves, used comp-offs, or existing assignments on that date.

7\. Calculate employee workload and preference scores.

8\. Prioritize employees with lower workloads and higher preference scores.

9\. Assign eligible employees until the minimum staffing requirement is met.

10\. Save the generated roster entries to the database.



The generator supports incremental and repeatable generation: existing scheduled entries are retained, and only missing staffing requirements are considered during subsequent runs.



\## Conflict Validation



The system checks for the following scheduling conflicts:



| Validation | Description |

|---|---|

| Double bookings | An employee assigned to multiple scheduled processes on the same date |

| Leave conflicts | Assignments during approved leave |

| Weekly-off conflicts | Assignments on an employee's weekly off |

| Holiday conflicts | Assignments on public holidays when the process does not operate |

| Staffing shortages | A process receiving fewer employees than its minimum staffing requirement |



\## Manual Reassignment



Administrators can manually change an employee assigned to a roster entry.



Before saving a reassignment, the backend verifies:

\- The employee is active.

\- The employee is assigned to the relevant process.

\- The employee is not on a weekly off.

\- The employee does not have approved leave on that date.

\- The employee does not have a used comp-off on that date.

\- The process operates on that date.

\- The employee is not already assigned to another scheduled process on that date.



The roster can then be revalidated to confirm that the change has not introduced conflicts.



\## Project Structure



```text

smart-roster-system/

│

├── backend/

│   ├── app/

│   │   ├── models/

│   │   ├── routes/

│   │   ├── schemas/

│   │   ├── services/

│   │   ├── config.py

│   │   ├── database.py

│   │   └── main.py

│   │

│   ├── create\_tables.py

│   ├── seed\_data.py

│   └── requirements.txt

│

├── frontend/

│   ├── public/

│   ├── src/

│   ├── package.json

│   └── index.html

│

├── .gitignore

└── README.md

```



\## Getting Started



\### Prerequisites



\- Python 3.10 or later

\- Node.js and npm

\- PostgreSQL



\### 1. Clone the repository



```bash

git clone https://github.com/HafsaBelim23/smart-roster-management-system.git

cd smart-roster-management-system

```



\### 2. Configure the backend



Navigate to the backend directory:



```bash

cd backend

```



Create and activate a virtual environment:



```bash

python -m venv .venv

```



Windows PowerShell:



```powershell

.\\.venv\\Scripts\\Activate.ps1

```



Install the backend dependencies:



```bash

pip install -r requirements.txt

```



Create a PostgreSQL database named:



```text

smart\_roster\_db

```



Create a `.env` file inside the backend directory with your local database credentials:



```env

DB\_HOST=localhost

DB\_PORT=5432

DB\_NAME=smart\_roster\_db

DB\_USER=postgres

DB\_PASSWORD=your\_password

```



Create the database tables and insert sample data:



```bash

python create\_tables.py

python seed\_data.py

```



Start the backend server:



```bash

uvicorn app.main:app --reload

```



Backend API:



```text

http://127.0.0.1:8000

```



Interactive API documentation:



```text

http://127.0.0.1:8000/docs

```



\### 3. Configure the frontend



Open another terminal and navigate to the frontend directory:



```bash

cd frontend

```



Install dependencies:



```bash

npm install

```



Start the frontend development server:



```bash

npm run dev

```



Frontend application:



```text

http://localhost:5173

```



\## Main API Endpoints



| Method | Endpoint | Purpose |

|---|---|---|

| GET | `/` | API health message |

| GET | `/health` | Health check |

| POST | `/roster/generate/{year}/{month}` | Generate monthly roster |

| GET | `/roster/validate/{year}/{month}` | Validate monthly roster |

| GET | `/roster/{year}/{month}` | Retrieve roster with optional filters |

| PATCH | `/roster/entry/{entry\_id}` | Reassign an employee |

| GET | `/roster/entry/{entry\_id}/eligible-employees` | Retrieve eligible replacement employees |

| GET | `/roster/dashboard/stats` | Retrieve dashboard statistics |

| GET | `/roster/filters/options` | Retrieve filter options |



\## Sample Test Scenarios



The application has been tested with multiple roster months, including December 2026, January 2027, and February 2027.



Validation checks confirmed:

\- No double bookings.

\- No approved leave conflicts.

\- No weekly-off conflicts.

\- No public holiday conflicts.

\- No staffing shortages.



Additional tests covered employee reassignment, eligibility checks, comp-off restrictions, and roster filtering.



\*\*Note:\*\* The seeded holiday records are sample data for testing and should be replaced with the applicable company holiday calendar in a production environment.



\## Future Improvements



\- Administrative interfaces for managing employees, assignments, leaves, and holidays.

\- Automated roster adjustments when employee availability changes.

\- More advanced scheduling and optimization algorithms.

\- Authentication and role-based access control.

\- Deployment and production monitoring.



\## Author



\*\*Hafsa Belim\*\*



GitHub: \[HafsaBelim23](https://github.com/HafsaBelim23)



