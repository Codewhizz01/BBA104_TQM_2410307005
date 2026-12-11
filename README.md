# BBAT104 Library Management System

A desktop Library Management System built in Python with SQLite, developed as the BBAT104 Fundamentals of Total Quality Management (TQM) course project. The application manages books, members, and book issue/return, and it was improved under the quality goal **Q02: Improve Performance**, with a focus on fast search, efficient database queries, optimised reports, and validated CSV import.

| Item | Details |
|---|---|
| Course | BBAT104: Fundamentals of TQM |
| Session | 2026–27 |
| Student | Divya |
| Roll Number | 2410307005 |
| Baseline system | Library Management System (roll number digit 1) |
| Quality goal | Q02: Improve Performance |
| Repository | `BBA104_TQM_2410307005` |
| GitHub | https://github.com/Codewhizz01/BBA104_TQM_2410307005 |

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Problem Statement](#2-problem-statement)
3. [Quality Objective](#3-quality-objective)
4. [Scope and User Roles](#4-scope-and-user-roles)
5. [Features](#5-features)
6. [System Architecture](#6-system-architecture)
7. [Process Flows](#7-process-flows)
8. [Database Design](#8-database-design)
9. [Project Structure](#9-project-structure)
10. [Technology Stack](#10-technology-stack)
11. [Installation and Setup](#11-installation-and-setup)
12. [Running the Application](#12-running-the-application)
13. [Using the Application](#13-using-the-application)
14. [Testing](#14-testing)
15. [Performance Results](#15-performance-results)
16. [Quality Management Tools](#16-quality-management-tools)
17. [Screenshots](#17-screenshots)
18. [Known Limitations](#18-known-limitations)
19. [Future Improvements](#19-future-improvements)
20. [Contributing and Commit Practice](#20-contributing-and-commit-practice)
21. [Author](#21-author)

---

## 1. Project Overview

The Library Management System (LMS) helps a librarian maintain a catalogue of books, register members, issue and return books, and view summary reports. The system stores all data in a local SQLite database and provides a graphical interface built with Python.

The project was built as an integrated software development and quality audit task. Each step of development is tied to a TQM principle: customer focus, continuous improvement through PDCA, process mapping with SIPOC, fact-based decisions using defect data, and error prevention through input validation (poka-yoke).

The system is sized for a realistic catalogue. The included sample data holds 10,004 titles and 30,108 copies across 8 categories.

---

## 2. Problem Statement

Manual library records and slow or error-prone digital systems create several operational problems:

- Searching a large catalogue takes too long when queries are not indexed.
- Invalid or duplicate data enters the catalogue during bulk imports.
- Copy counts can drift from reality after issue and return operations.
- Reports load slowly when they read every row instead of summarising in the database.
- Librarians receive little feedback when an import partly fails.

This project addresses these problems by building search, reports, and import features that are fast, validated, and transparent about errors.

---

## 3. Quality Objective

**Goal:** Q02: Improve Performance

**Target:** Keep search and report response times low and measurable on a catalogue of about 10,000 titles, and give the librarian clear accept and reject counts for every CSV import.

**Selected Q02 features (5 of the suggested set):**

1. **Dashboard:** summary totals and charts on one screen
2. **Fast Search:** partial-match search on title, author, and ISBN, with pagination
3. **Optimised Reports:** totals computed with SQL aggregation
4. **CSV Import:** row-by-row validation with accepted and rejected counts
5. **Efficient DB Queries:** indexed columns used in search and filter queries

---

## 4. Scope and User Roles

### 4.1 In Scope

- Book catalogue management (add, edit, delete, search)
- Member management (add, edit, delete)
- Book issue and return by Issue ID
- Dashboard with totals, copy availability, and category charts
- Reports: Overdue Books, Most Issued Books, Category Summary, and Export to CSV
- CSV import of books with validation
- Sample data loader for 10,000 books
- Automated unit tests for input validators

### 4.2 Out of Scope

- Multi-user login and authentication
- Fine calculation and payment
- Online access for members
- Network or cloud database

### 4.3 User Roles

| Role | Description | Main Activities |
|---|---|---|
| Librarian (primary user) | Staff member operating the desktop application | Manage books and members, issue and return books, view reports, import CSV |
| Member | Library borrower (data subject, not a user of the app) | Borrows and returns books through the librarian |
| Developer and tester | Project author | Maintains code, runs tests, records defects and quality tools |

---

## 5. Features

### 5.1 Feature Summary

| Module | Capabilities |
|---|---|
| Dashboard | Total titles, total copies, available copies, members, issued now, overdue count, copy availability donut chart, titles-by-category bar chart, Refresh button |
| Books | Add, update, delete, clear form, search with pagination (Prev, Next), Import CSV, Load 10,000 sample books, timing shown after each query |
| Members | Add, update, delete, list of members with IDs **[VERIFY field list]** |
| Issue / Return | Issue a book to a member by Book ID and Member ID; return a book using its Issue ID; list of current issues with title, member, issue date, and due date |
| Reports | Overdue Books, Most Issued Books, Category Summary (titles, copies, available per category), Export to CSV, timing shown after each report |

### 5.2 Input Validation

The validators in `utils/` reject malformed input before it reaches the database:

| Field | Rule |
|---|---|
| ISBN | Must be 10 or 13 digits; hyphens and spaces allowed **[VERIFY]** |
| Phone | Must be 10 digits |
| Email | Must match a standard email pattern |
| Copies | Must be a positive whole number |

Invalid CSV rows are skipped and reported with the row number and reason, for example: `Row 4: ISBN must be 10 or 13 digits`.

### 5.3 Error Handling

- Errors are written to `data/error.log`.
- Users see a friendly message box (for example, "Member not found") instead of a crash.
- Database writes are wrapped so a failed operation does not leave partial data **[VERIFY transaction handling]**.

---

## 6. System Architecture

The application follows a layered structure. The user interface calls service logic, which calls the database layer. Validators and configuration are shared.

```mermaid
flowchart TB
    subgraph UI["Presentation Layer (ui/)"]
        D[Dashboard]
        B[Books Screen]
        M[Members Screen]
        I[Issue / Return Screen]
        R[Reports Screen]
    end

    subgraph MOD["Application Layer (modules/)"]
        BM[Book Module]
        MM[Member Module]
        IM[Issue Module]
        RM[Report Module]
        CI[CSV Import Module]
    end

    subgraph UT["Shared Utilities (utils/)"]
        V[Validators: ISBN, phone, email, copies]
        L[Logger]
    end

    subgraph DB["Data Layer (database/)"]
        DBC[(SQLite: data/library.db)]
    end

    CFG[config.py: paths and settings]
    LOG[(data/error.log)]

    D --> RM
    B --> BM
    B --> CI
    M --> MM
    I --> IM
    R --> RM

    BM --> V
    MM --> V
    CI --> V
    IM --> V

    BM --> DBC
    MM --> DBC
    IM --> DBC
    RM --> DBC
    CI --> DBC

    BM --> L
    IM --> L
    CI --> L
    L --> LOG
    CFG -.-> DBC
    CFG -.-> LOG
```

### 6.1 Layer Responsibilities

- **Presentation (`ui/`):** draws windows, buttons, tables, and charts. Contains no SQL.
- **Application (`modules/`):** business rules such as issue checks and import logic.
- **Utilities (`utils/`):** validators and logging helpers used by all layers.
- **Data (`database/`):** opens the SQLite connection, creates tables and indexes, and runs queries.
- **Configuration (`config.py`):** file paths, database name, and fixed settings.

---

## 7. Process Flows

### 7.1 Use Case Diagram

```mermaid
flowchart LR
    L((Librarian))
    M((Member))

    subgraph LMS["Library Management System"]
        UC1([Manage books])
        UC2([Manage members])
        UC3([Search books])
        UC4([Issue book])
        UC5([Return book])
        UC6([View dashboard])
        UC7([Generate reports])
        UC8([Import books from CSV])
    end

    L --> UC1
    L --> UC2
    L --> UC3
    L --> UC4
    L --> UC5
    L --> UC6
    L --> UC7
    L --> UC8
    M -. borrows via .-> UC4
    M -. returns via .-> UC5
```

### 7.2 Issue Book Sequence

```mermaid
sequenceDiagram
    actor Librarian
    participant UI as Issue Screen
    participant IM as Issue Module
    participant V as Validators
    participant DB as SQLite

    Librarian->>UI: Enter Book ID and Member ID
    Librarian->>UI: Click Issue Book
    UI->>IM: issue_book(book_id, member_id)
    IM->>DB: Find member
    alt Member not found
        DB-->>IM: No row
        IM-->>UI: Error: Member not found
        UI-->>Librarian: Message box
    else Member found
        IM->>DB: Check available copies
        alt No copies available
            DB-->>IM: available = 0
            IM-->>UI: Error: No copies available
            UI-->>Librarian: Message box
        else Copies available
            IM->>DB: Insert issue record
            IM->>DB: Decrease available copies by 1
            DB-->>IM: Success
            IM-->>UI: Issue ID
            UI-->>Librarian: Success and new row in list
        end
    end
```

### 7.3 Return Book Sequence

```mermaid
sequenceDiagram
    actor Librarian
    participant UI as Issue Screen
    participant IM as Issue Module
    participant DB as SQLite

    Librarian->>UI: Enter Issue ID
    Librarian->>UI: Click Return Book
    UI->>IM: return_book(issue_id)
    IM->>DB: Find open issue
    alt Issue not found or already returned
        DB-->>IM: No open issue
        IM-->>UI: Error message
    else Open issue found
        IM->>DB: Set return date
        IM->>DB: Increase available copies by 1
        DB-->>IM: Success
        IM-->>UI: Book returned
    end
```

### 7.4 CSV Import Flow

```mermaid
flowchart TD
    A([Librarian clicks Import CSV]) --> B[Select CSV file]
    B --> C[Read header and rows]
    C --> D{More rows?}
    D -- Yes --> E[Read next row]
    E --> F{Required fields present?}
    F -- No --> G[Reject row and record reason]
    F -- Yes --> H{ISBN valid 10 or 13 digits?}
    H -- No --> G
    H -- Yes --> I{Copies valid positive number?}
    I -- No --> G
    I -- Yes --> J{ISBN already exists?}
    J -- Yes --> G
    J -- No --> K[Insert book row]
    K --> D
    G --> D
    D -- No --> L[Show summary: imported, skipped, issues, time in ms]
    L --> M([Done])
```

### 7.5 Search Flow

```mermaid
flowchart LR
    A[Enter title, author, or ISBN] --> B[Click Search]
    B --> C[Start timer]
    C --> D[Query indexed columns with LIKE]
    D --> E[Fetch one page of 100 rows]
    E --> F[Stop timer]
    F --> G[Show rows and time in ms]
    G --> H{Next or Prev?}
    H -- Next --> D
    H -- Prev --> D
```

---

## 8. Database Design

### 8.1 Entity Relationship Diagram

**[VERIFY]** Column names below follow the implemented design. Check them against `database/db.py` before final submission.

```mermaid
erDiagram
    BOOKS ||--o{ ISSUES : "is issued as"
    MEMBERS ||--o{ ISSUES : "borrows"

    BOOKS {
        integer id PK
        text isbn UK
        text title
        text author
        text category
        integer total_copies
        integer available_copies
    }

    MEMBERS {
        integer id PK
        text name
        text phone
        text email
    }

    ISSUES {
        integer issue_id PK
        integer book_id FK
        integer member_id FK
        text issue_date
        text due_date
        text return_date
    }
```

### 8.2 Indexes (Efficient DB Queries)

| Table | Indexed column(s) | Purpose |
|---|---|---|
| books | `isbn` (unique) | Fast lookup and duplicate prevention |
| books | `title` | Fast partial-title search |
| books | `author` | Fast author search |
| books | `category` | Fast category summary and filter |
| issues | `member_id`, `book_id` | Fast member and book history lookups |

### 8.3 Data Integrity Rules

- ISBN is unique, so duplicates are rejected at the database level.
- `available_copies` never goes below 0 and never exceeds `total_copies`.
- An issue record cannot be returned twice.

---

## 9. Project Structure

```
BBA104_TQM_2410307005/
├── main.py                  # Application entry point
├── config.py                # Paths, database name, settings
├── requirements.txt         # Python dependencies
├── README.md                # This file
├── .gitignore               # Excludes data files and cache
│
├── ui/                      # Windows and screens (Dashboard, Books, Members, Issue, Reports)
├── modules/                 # Business logic: books, members, issues, reports, CSV import
├── database/                # SQLite connection, schema, indexes, queries
├── utils/                   # Validators and logger
├── data/                    # library.db and error.log (not committed)
│
├── tests/
│   ├── __init__.py          # Makes tests a package
│   └── test_basic.py        # Unit tests for validators
│
├── tqm/                     # TQM tools
│   ├── defect_log.csv       # Defect log D01 to D14
│   ├── fmea.csv             # FMEA matrix with RPN
│   └── generate_charts.py   # Builds Pareto, fishbone, checksheet
│
└── docs/
    ├── SRS_Library_Management.docx
    ├── USER_MANUAL.md
    ├── PDCA_log.md
    ├── screenshots/         # Application and diagram screenshots
    └── tqm/                 # Generated charts, checksheet, SIPOC, PDCA
```

---

## 10. Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3.12 |
| Database | SQLite 3 (`sqlite3` standard library) |
| User interface | **[VERIFY: Tkinter or CustomTkinter]** |
| Charts (in app) | **[VERIFY: library used for dashboard charts]** |
| Charts (TQM tools) | Matplotlib |
| Data handling | Pandas **[VERIFY if used]** |
| Testing | `unittest` (standard library) |
| Version control | Git and GitHub, via GitHub Desktop and command line |
| Editor | Visual Studio Code |
| Operating system | Windows |

---

## 11. Installation and Setup

### 11.1 Prerequisites

- Windows 10 or 11
- Python 3.12 (3.x works for the core app; the project was built on 3.12)
- Visual Studio Code
- Git and GitHub Desktop (optional, for version control)

### 11.2 Steps

1. **Clone the repository**

   ```bash
   git clone https://github.com/Codewhizz01/BBA104_TQM_2410307005.git
   cd BBA104_TQM_2410307005
   ```

2. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Create the data folder** if it does not exist

   ```bash
   mkdir data
   ```

4. **Run the application once** to create the database and tables

   ```bash
   python main.py
   ```

5. **Optional: load sample data.** Click **Load 10,000 Sample Books** on the Books screen.

### 11.3 Verify the Installation

```bash
python -m unittest tests.test_basic -v
```

The last line should read `OK`.

---

## 12. Running the Application

```bash
python main.py
```

On first launch the dashboard shows zero titles. Load the sample data or import a CSV file to fill the catalogue.

### 12.1 Generating the Quality Charts

```bash
python tqm/generate_charts.py
```

This reads `tqm/defect_log.csv` and writes the Pareto chart, fishbone diagram, and checksheet to `docs/tqm/`.

---

## 13. Using the Application

### 13.1 Dashboard

Shows total titles, total copies, available copies, members, books issued now, and overdue books. Click **Refresh** to reload the figures.

### 13.2 Books

1. Type in the **Search** box and click **Search**. Partial titles, authors, and ISBNs all work.
2. Use **Prev** and **Next** to move between pages of 100 rows.
3. Select a row to fill the form at the bottom.
4. Click **Add**, **Update**, or **Delete** as needed.
5. Click **Import CSV** to load a file. The result shows imported and skipped counts, the reasons for skipped rows, and the time taken in milliseconds.

**CSV format expected:**

```csv
isbn,title,author,category,copies
9780262033848,Introduction to Algorithms,Cormen,Technology,2
9780131103627,The C Programming Language,Kernighan,Technology,1
```

### 13.3 Members

Add, edit, or delete members. Each member receives a Member ID, which is needed for issuing books.

### 13.4 Issue and Return

**To issue a book:**
1. Enter the **Book ID** from the Books screen.
2. Enter the **Member ID**.
3. Click **Issue Book**. The new issue appears in the list with an Issue ID.

**To return a book:**
1. Find the Issue ID in the list.
2. Enter it in the **Issue ID** field.
3. Click **Return Book**.

### 13.5 Reports

- **Overdue Books:** books past their due date.
- **Most Issued Books:** titles ranked by number of issues.
- **Category Summary:** titles, copies, and available copies per category.
- **Export to CSV:** saves the current report to a file.

---

## 14. Testing

### 14.1 Automated Unit Tests

| Test | What it checks |
|---|---|
| `test_isbn_ok` | A valid ISBN-13 is accepted and normalised |
| `test_isbn_bad` | An ISBN of 4 digits raises `ValueError` |
| `test_phone` | A 10-digit phone is accepted; a 5-digit phone raises `ValueError` |
| `test_email` | A valid email passes; an invalid one is rejected |
| `test_copies` | Positive copies pass; zero or negative copies are rejected |

**Latest result:** `Ran 5 tests ... OK`

### 14.2 Manual Test Cases

| ID | Test | Expected Result | Result |
|---|---|---|---|
| TC01 | Launch app and view dashboard | Totals match data | Pass |
| TC02 | Search by partial title | Matching rows shown with timing | Pass |
| TC03 | Search by ISBN | Exact book shown | Pass |
| TC04 | Reports: Category Summary | Totals equal dashboard (10,004 titles, 30,108 copies) | Pass |
| TC05 | CSV import with 2 valid rows and 1 invalid row | Imported 1 (duplicate skipped), 2 skipped, reason shown | Pass |
| TC06 | Issue book to valid member | Available copies drop by 1 | Pass |
| TC07 | Issue book to unknown member | "Member not found" shown | Pass |
| TC08 | Return book by Issue ID | Available copies rise by 1 | Pass |
| TC09 | Refresh dashboard after each action | Figures update correctly | Pass |

### 14.3 Defect Handling

All defects found during development are logged in `tqm/defect_log.csv` with ID, date, module, category, severity, status, and description. Fourteen defects (D01 to D14) are recorded, and 13 are marked Fixed. See Section 16.

---

## 15. Performance Results

Measured on the development laptop with the 10,004-title sample catalogue.

| Operation | Time | Notes |
|---|---|---|
| Books search (100 rows, first page) | 0.9 ms | Page load after search |
| Search by partial title | 2.9 ms | Single result |
| Category Summary report | 10.0 ms | 8 categories |
| CSV import (3 rows) | 192 ms | Includes validation and duplicate check |
| Unit test suite (5 tests) | 0.002 s | `unittest` run time |

These figures come from the timing labels in the application and the test runner output. Results will vary by machine.

---

## 16. Quality Management Tools

### 16.1 SIPOC Diagram

| Suppliers | Inputs | Process | Outputs | Customers |
|---|---|---|---|---|
| Librarian (admin) | Book details: ISBN, title, author, category, copies | Add, edit, delete books | Updated catalogue | Librarian |
| Publisher or CSV source | CSV file of books | Import and validate CSV rows | Import summary: accepted and rejected rows | Librarian |
| Librarian | Search query (title, author, ISBN) | Search books | Matching book list with timing | Members, Librarian |
| Member | Member ID and Book ID | Issue and return book | Issue record, updated available copies | Member |
| Librarian | Report request | Generate reports | Totals, category summary, most issued, overdue | Library management |

### 16.2 Process Flow

See Section 7 for the use case, issue, return, import, and search flows.

### 16.3 FMEA Matrix

RPN = Severity × Occurrence × Detection. Scale: 1 (low) to 10 (high).

| Failure Mode | Effect | Severity | Occurrence | Detection | RPN | Mitigation |
|---|---|---|---|---|---|---|
| Issue/return updates wrong copy count | Available count does not match reality | 8 | 4 | 5 | 160 | Single transaction for issue and return; check counts after each action |
| Duplicate ISBN added | Same book listed twice | 6 | 5 | 3 | 90 | Unique ISBN constraint; check before add |
| Invalid CSV row accepted | Bad data in catalogue | 6 | 4 | 4 | 96 | Validate ISBN length and required fields per row; report rejects |
| Slow search on large catalogue | Librarian waits for results | 5 | 5 | 4 | 100 | Index title, author, ISBN; measure with timing |
| Issue to unknown member | Book issued without a valid member | 7 | 3 | 2 | 42 | Check Member ID exists before issue; show Member not found |
| Crash on Refresh or report load | App stops during report | 8 | 2 | 4 | 64 | Catch exceptions; show friendly alert |

**Highest-risk failure mode:** issue/return copy count mismatch (RPN 160). It is the first item for mitigation review.

### 16.4 Defect Log Summary

| Module | Defects |
|---|---|
| Setup / Environment | 3 |
| Database | 2 |
| UI | 5 |
| Tests | 1 |
| Git | 1 |
| Utils | 2 |
| **Total** | **14** |

Category counts used for the Pareto chart: Environment/Setup 3, File Handling 3, Syntax/Typo 2, and one each for Missing Code, Version Control, Input Error, Usability, Data Integrity, and Data Validation.

### 16.5 Pareto Analysis (80/20)

The Pareto chart (`docs/tqm/pareto.png`) shows defect counts by category, sorted high to low, with a cumulative percentage line and an 80% reference line. With 14 defects spread across 9 categories, the top two categories account for about 43% of defects. The 80/20 pattern is weak at this sample size, which is itself a finding: defects are spread widely rather than concentrated in one cause.

### 16.6 Ishikawa (Fishbone) Diagram

The fishbone diagram (`docs/tqm/fishbone.png`) groups root causes under four categories:

- **People:** Member ID entered wrongly; Import CSV button missed; unclear error messages
- **Process:** issue and return not checked each time; no per-row feedback during CSV import; no validation before add
- **Software Code:** file named `_init_.py` instead of `__init__.py`; non-atomic copy count update; unhandled exception on report load
- **Infrastructure:** commands run in wrong folder or shell; Git remote not set; pip install failed offline

### 16.7 Checksheet

`docs/tqm/checksheet.csv` counts defects by module and category. Total defects recorded: **14**.

### 16.8 PDCA Cycle

The PDCA cycle for search and issue reliability is documented in `docs/PDCA_log.md`.

- **Plan:** issue/return copy count must match issued records; target zero mismatches in 10 issue-return tests.
- **Do:** added the return-by-Issue-ID flow, checked Available count after each action, and tested with book 10002.
- **Check:** book 10002 returned to correct availability; search measured at 2.9 ms; Category Summary at 10.0 ms.
- **Act:** standardised return steps in the user manual; next step is an automated test for copy count.

---

## Stakeholder List

| Stakeholder | Role in the system | Interest in the system |
|---|---|---|
| Librarian | Primary user; runs the desktop app daily | Fast search, correct copy counts, easy CSV import, clear error messages |
| Library members | Borrow and return books through the librarian | Finding a book quickly and having the correct availability shown |
| Library management | Oversees library operations and reports | Accurate totals, category summaries, overdue and most-issued reports |
| Developer (student) | Builds, tests, and documents the system | Maintainable code, passing tests, measurable quality improvements |
| Course instructor | Assesses the project against the TQM rubric | Evidence of SRS, FMEA, SIPOC, Pareto, fishbone, PDCA, and testing |

## Voice of Customer

The voice of customer records what users need, stated in their own terms, and what each need means for the design.

| What the customer says | What it means | How the system responds |
|---|---|---|
| "Searching takes too long on a big catalogue." | Search must be fast on about 10,000 titles | Indexed search on title, author, and ISBN; timing shown on screen (2.9 ms) |
| "Duplicate or wrong books appear after importing a file." | Imports must not add bad or repeated data | Each CSV row is validated; duplicates and invalid rows are rejected |
| "I don't know why my import failed." | The librarian needs the reason for each rejected row | Import summary shows accepted and rejected counts with row numbers and reasons |
| "The available count was wrong after a return." | Copy counts must always match issued records | Issue and return checks run before saving; copies go down on issue and up on return |
| "The system stops or gives an unclear error." | Errors must be handled and explained | Friendly message boxes such as "Member not found"; errors are logged to a file |

> **Note:** the quotes above describe the need in the customer's voice. They are not recorded interviews. If your instructor expects real feedback, ask two or three librarians or classmates what they would want, and replace the quotes with their actual words.

## Poka-Yoke and Process Controls

Poka-yoke means designing the system so that errors are prevented or caught at the point where they happen. Process controls are the checks and measurements that keep each process within its expected limits.

### Poka-Yoke Devices

| Device | Error it prevents | How it works in the system | Type |
|---|---|---|---|
| ISBN length check | Books added with an incomplete or mistyped ISBN | Accepts only 10 or 13 digits; anything else is rejected | Prevention |
| Phone number check | Members saved with an invalid phone number | Requires exactly 10 digits | Prevention |
| Email format check | Members saved with an unusable email address | Requires a standard email pattern | Prevention |
| Copy count check | Zero or negative copies entered | Copies must be a positive whole number | Prevention |
| Member existence check | Books issued to an unknown or mistyped member | Looks up the Member ID before issuing; shows "Member not found" if missing | Prevention |
| Availability check | Issuing a book when no copy is free | Checks available copies before issuing; stops the issue if none are left | Prevention |
| Duplicate ISBN check | The same book added twice | Checks the ISBN before adding; duplicates are rejected and reported | Prevention |
| Row-by-row CSV validation | Bad rows entering the catalogue during import | Each row is checked; invalid rows are skipped and listed with a row number and reason | Detection and prevention |
| Error logging | Errors going unnoticed | Errors are written to `data/error.log` for later review | Detection |

### Process Controls

| Control point | What is measured | Expected limit | Action if out of limit |
|---|---|---|---|
| Search | Response time for a partial title search | Under 100 ms on about 10,000 titles (measured at 2.9 ms) | Review indexes and query design |
| Category report | Response time for Category Summary | Under 100 ms (measured at 10.0 ms) | Review aggregation query |
| CSV import | Accepted and rejected row counts | Every rejected row has a reason shown | Fix the validation rule or the source file |
| Copy count | Available plus issued equals total copies | Must always match | Check the issue and return logic |
| Unit tests | Validator tests passing | 5 of 5 pass | Fix the failing validator before release |

### Summary

The system prevents most input errors at entry, so bad data is rejected before it reaches the database. Where an error still gets through, it is detected and logged. The process controls measure speed and accuracy, so any drift from the target is visible and can be acted on.



## 17. Screenshots

| # | Screen | File |
|---|---|---|
| 1 | Dashboard | [01_dashboard.png](docs/screenshots/01_dashboard.png) |
| 2 | Search results | [02_search.png](docs/screenshots/02_search.png) |
| 3 | Search timing and unit tests | [03_search_timing.png](docs/screenshots/03_search_timing.png) |
| 4 | Reports | [04_reports.png](docs/screenshots/04_reports.png) |
| 5 | CSV import result | [05_csv_import.png](docs/screenshots/05_csv_import.png) |
| 6 | Issue and return | [06_issue_return.png](docs/screenshots/06_issue_return.png) |
| 7 | Process flow | [07_process_flow.png](docs/screenshots/07_process_flow.png) |

---

## 18. Known Limitations

- Single-user desktop application; no login or role-based access yet.
- Local SQLite file only; no network sharing.
- Fines and due-date penalties are not calculated.
- Member ID must be typed; no lookup by member name.
- CSV import reports duplicates but does not offer an update option.
- Pareto analysis uses a small sample, so the 80/20 pattern is not strongly visible.
- Some defect entries use placeholder-level causes, to be refined as more data is collected.

---

## 19. Future Improvements

- Add login with librarian and admin roles.
- Calculate fines for overdue books.
- Add member search by name.
- Show a progress bar during large CSV imports.
- Add an automated test for the issue and return copy count.
- Package the application as a Windows executable.

---

## 20. Contributing and Commit Practice

This is an academic project. Changes are committed in small, meaningful steps, each describing one piece of work.

**Commit message style:**

```
Add FMEA matrix with RPN values
Fix Member ID lookup in issue module
Update fishbone causes to match project defects
```

**Branch:** `main`

---

## 21. Author

**Divya**
BCA Data Science and Cyber Security, Amrapali University, Haldwani
Roll Number: 2410307005
Course: BBAT104 Fundamentals of TQM, Session 2026–27

---

## License

Academic project. Not licensed for commercial use. 