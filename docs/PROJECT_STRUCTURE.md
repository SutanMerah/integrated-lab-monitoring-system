# PROJECT STRUCTURE

## Integrated Lab Monitoring System

Oracle-Native Client-Server Laboratory Monitoring System

---

# PROJECT ARCHITECTURE PRINCIPLE

```text
Oracle Database = Server Authority
Desktop Applications = Thin Operational Clients
```

Seluruh autentikasi, authorization, session, privilege, dan transaction management ditangani langsung oleh Oracle Database.

Desktop application hanya bertindak sebagai operational terminal yang terhubung langsung ke Oracle Database menggunakan python-oracledb.

---

# ROOT PROJECT STRUCTURE

```text
integrated-lab-monitoring-system/
│
├── admin_client/
├── student_client/
├── shared/
├── sql/
├── docs/
├── logs/
│
├── run_admin.py
├── run_student.py
├── requirements.txt
├── .env.example
└── .gitignore
```

---

# DIRECTORY RESPONSIBILITIES

---

# /admin_client

Purpose:
Administrative desktop application.

Ownership:
Admin-side operational interface.

Responsibilities:

* administrator login
* client monitoring
* command creation
* session monitoring
* activity log viewing
* dashboard rendering

This module MUST NOT:

* perform authentication authority
* replace Oracle privilege management
* manage security independently from Oracle

---

## Structure

```text
admin_client/
├── app.py
├── services/
└── ui/
```

---

## admin_client/app.py

Purpose:
Main startup entrypoint for admin desktop client.

Responsibilities:

* initialize tkinter
* initialize shared services
* initialize UI dispatcher
* start admin UI lifecycle

---

## admin_client/services/

Purpose:
Admin-side operational services.

Responsibilities:

* Oracle connection usage
* monitoring queries
* command submission
* dashboard data refresh

Business authority must remain inside Oracle Database.

---

## admin_client/ui/

Purpose:
Tkinter graphical interface for administrator.

Responsibilities:

* login window
* monitoring dashboard
* command buttons
* session display
* activity log display

Tkinter UI must remain on main thread.

---

# /student_client

Purpose:
Student/client terminal desktop application.

Ownership:
Client-side operational terminal.

Responsibilities:

* Oracle USER authentication
* heartbeat update
* command polling
* lock/unlock simulation
* reconnect handling

This module MUST NOT:

* bypass Oracle privilege separation
* authenticate users manually
* create local security authority

---

## Structure

```text
student_client/
├── app.py
├── services/
└── ui/
```

---

## student_client/app.py

Purpose:
Main startup entrypoint for student desktop client.

Responsibilities:

* initialize tkinter
* initialize Oracle session
* initialize worker threads
* initialize reconnect handling

---

## student_client/services/

Purpose:
Client operational services.

Responsibilities:

* heartbeat loop
* command polling
* command execution updates
* reconnect management

---

## student_client/ui/

Purpose:
Student/client tkinter interface.

Responsibilities:

* login form
* terminal status display
* lock screen rendering
* reconnect notification

---

# /shared

Purpose:
Shared reusable modules used by all desktop clients.

Ownership:
Cross-application infrastructure layer.

This folder contains no business authority.

---

## Structure

```text
shared/
├── config/
├── logging/
├── database/
└── threading/
```

---

# shared/config/

Purpose:
Application configuration management.

Responsibilities:

* environment variable loading
* deployment configuration
* Oracle host configuration
* application constants

This module MUST NOT:

* store Oracle login credentials
* hardcode passwords

---

# shared/logging/

Purpose:
Centralized logging utilities.

Responsibilities:

* rotating log files
* console logging
* error tracking
* reconnect logging
* Oracle exception logging

---

# shared/database/

Purpose:
Reusable Oracle database connection layer.

Responsibilities:

* Oracle connection creation
* Oracle session validation
* reconnect support
* connection lifecycle management

IMPORTANT RULES:

* each Oracle USER creates its own Oracle session
* Oracle sessions must not be shared between authenticated users
* connection pooling must not bypass Oracle privilege separation

This layer must remain Oracle-native.

---

# shared/threading/

Purpose:
Background worker infrastructure.

Responsibilities:

* polling workers
* heartbeat workers
* reconnect workers
* queue-based UI dispatching

Threading Rules:

* tkinter UI runs only on main thread
* background workers must not directly update tkinter widgets
* inter-thread communication uses queue + tkinter after()

---

# /sql

Purpose:
Oracle Database architecture and server-side logic.

Ownership:
Core server authority layer.

IMPORTANT:
Oracle Database is the primary server system.

---

## Structure

```text
sql/
├── 00_init/
├── 01_schema/
├── 02_roles/
├── 03_users/
├── 04_tables/
├── 05_sequences/
├── 06_views/
├── 07_procedures/
├── 08_triggers/
└── 09_scheduler/
```

---

# sql/00_init/

Purpose:
Initial environment bootstrap.

Responsibilities:

* environment preparation
* base initialization scripts

---

# sql/01_schema/

Purpose:
Schema creation scripts.

Responsibilities:

* LAB_CORE schema initialization
* schema-level configuration

---

# sql/02_roles/

Purpose:
Oracle ROLE management.

Responsibilities:

* admin_role
* client_role
* privilege grouping

---

# sql/03_users/

Purpose:
Oracle USER management.

Responsibilities:

* CREATE USER scripts
* GRANT ROLE scripts

IMPORTANT:
Users are authenticated directly by Oracle Database.

No tbl_users authentication system is allowed.

---

# sql/04_tables/

Purpose:
Core database table definitions.

Responsibilities:

* lab_client_status
* lab_command_queue
* lab_activity_logs
* lab_sessions

---

# sql/05_sequences/

Purpose:
Primary key sequence generators.

Responsibilities:

* sequence creation
* identity generation

---

# sql/06_views/

Purpose:
Database abstraction layer.

Responsibilities:

* monitoring views
* privilege boundary abstraction
* simplified query access

---

# sql/07_procedures/

Purpose:
Server-side business operations.

Responsibilities:

* heartbeat procedures
* command procedures
* session procedures
* logging procedures

Business-critical operations should prefer Oracle procedures.

---

# sql/08_triggers/

Purpose:
Automatic Oracle event handling.

Responsibilities:

* activity logging
* command logging
* automatic status updates

---

# sql/09_scheduler/

Purpose:
Database background jobs.

Responsibilities:

* offline detection
* cleanup jobs
* periodic maintenance

Uses:

* DBMS_SCHEDULER

---

# /docs

Purpose:
Project documentation and engineering governance.

Responsibilities:

* project constitution
* AI implementation rules
* development phases
* architecture documentation

This folder acts as:

```text
project engineering authority
```

---

# /logs

Purpose:
Application runtime logs.

Responsibilities:

* application logs
* reconnect logs
* Oracle exception logs
* debugging information

Logs must not contain:

* Oracle passwords
* sensitive credentials

---

# ROOT FILES

---

# run_admin.py

Purpose:
Admin client launcher.

Responsibilities:

* start admin desktop application

---

# run_student.py

Purpose:
Student client launcher.

Responsibilities:

* start student desktop application

---

# requirements.txt

Purpose:
Python dependency definition.

Responsibilities:

* define runtime packages
* define deployment dependencies

---

# .env.example

Purpose:
Deployment environment template.

Responsibilities:

* Oracle host configuration
* Oracle service configuration
* deployment variables

IMPORTANT:
This file must not contain real credentials.

---

# .gitignore

Purpose:
Git exclusion rules.

Responsibilities:

* ignore logs
* ignore runtime cache
* ignore local environment files

---

# DATABASE OWNERSHIP MODEL

```text
Oracle Database
    ↓
LAB_CORE Schema
    ↓
ROLE-based privilege management
    ↓
Oracle USER authenticated sessions
```

---

# THREADING ARCHITECTURE

```text
Main Thread
    ├── tkinter UI
    ├── rendering
    └── user interaction

Background Threads
    ├── heartbeat worker
    ├── command polling worker
    └── reconnect worker
```

Background workers must communicate with UI using queue dispatching.

---

# COMMAND LIFECYCLE

```text
PENDING
↓
RECEIVED
↓
EXECUTED
↓
FAILED
```

Rules:

* commands execute only once
* clients only access their own commands
* command execution must be logged

---

# ENGINEERING PRIORITY

```text
CLIENT-SERVER ORACLE ARCHITECTURE
>
FEATURE COMPLEXITY
```

---

# FINAL SYSTEM PHILOSOPHY

```text
Oracle is not merely storage.

Oracle is the server authority.
```
