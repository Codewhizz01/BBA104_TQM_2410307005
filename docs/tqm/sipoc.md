# SIPOC: Library Management System

| Suppliers | Inputs | Process | Outputs | Customers |
|---|---|---|---|---|
| Librarian (admin) | Book details: ISBN, title, author, category, copies | Add, edit, delete books | Updated catalogue | Librarian |
| Publisher or CSV source | CSV file of books | Import and validate CSV rows | Import summary: accepted and rejected rows | Librarian |
| Librarian | Search query (title, author, ISBN) | Search books | Matching book list with timing | Members, Librarian |
| Member | Member ID and Book ID | Issue and return book | Issue record, updated available copies | Member |
| Librarian | Report request | Generate reports | Totals, category summary, most issued, overdue | Library management |