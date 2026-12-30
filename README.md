# Lost & Found Management Platform

DBMS project, 7th semester, University of Management and Technology.

A web app to report lost and found items, claim them, and return them to their owners after an admin has checked the claim.

**Built with:** HTML, Bootstrap, JavaScript, Python Flask, pyodbc, Microsoft SQL Server

## Run the app

You need Python 3.10 or newer, SQL Server 2017 or newer (Express is fine), SSMS, and [ODBC Driver 17 or 18 for SQL Server](https://learn.microsoft.com/sql/connect/odbc/download-odbc-driver-for-sql-server).

1. In SSMS, run the files in `database/` in this order: `01_schema.sql`, `02_views_trigger_procedures.sql`, `03_sample_data.sql`.
2. In `config.py`, set `DB_SERVER` to the server name shown in SSMS.
3. In a terminal inside the project folder:

   ```
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   python app.py
   ```
4. Open http://127.0.0.1:5000

| Demo account | Email | Password |
|---|---|---|
| Admin | admin@example.com | Demo@123 |
| User | ali@example.com | Demo@123 |
| User | sara@example.com | Demo@123 |

These accounts are for testing only. A detailed guide in Roman Urdu is in `docs/SETUP_GUIDE.md`.

## Core features

| Feature | Add | View | Edit | Delete | Files |
|---|---|---|---|---|---|
| Item reports | New report | Browse, search, item page | While Open | If it has no claims | `routes/items.py`, `templates/items/` |
| Ownership claims | Item page | My claims | While Pending | While Pending | `routes/claims.py`, `templates/claims/` |
| Messages | Item page, reply | Messages | Own messages | Own messages without replies | `routes/inquiries.py`, `templates/inquiries/` |

## Who can see what

| | Guest | User | Admin |
|---|---|---|---|
| Browse and search items | Yes | Yes | Yes |
| Private details of an item | No | Own items | Yes |
| Claims and evidence | No | Own claims | Yes |
| Messages | No | Own conversations | Own conversations |
| Admin pages | No | No | Yes |

## Database

Seven related tables: Users, Categories, Items, Claims, Inquiries, Notifications, ItemHistory.

![ER diagram](docs/ER_Diagram.png)

## Who did what

Fill in this table with the work each member really did.

| Member | Student ID | Core feature | Other work |
|---|---|---|---|
| Amna Shakil | F2023266513 | | |
| Farheen Khan | F2023266519 | | |

## Licence note

`static/css/bootstrap.min.css` (Bootswatch Cerulean) and `static/js/bootstrap.bundle.min.js` (Bootstrap 5.3.2) are MIT licensed.
