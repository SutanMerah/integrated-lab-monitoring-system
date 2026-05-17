# AI IMPLEMENTATION RULES

## CORE PRINCIPLE

- Oracle Database is the server authority.
- Desktop applications are thin operational clients.
- Authentication must be handled directly by Oracle USER login.

---

## FORBIDDEN PATTERNS

DO NOT:
- create tbl_users authentication tables
- implement JWT authentication
- implement Flask authentication
- redesign system into web CRUD architecture
- use SYSTEM user for application runtime
- move business authority fully into Python

---

## REQUIRED ORACLE FEATURES

MUST USE:
- Oracle USER
- Oracle ROLE
- Oracle GRANT
- Oracle PROCEDURE
- Oracle TRIGGER
- Oracle VIEW
- DBMS_SCHEDULER
- Oracle TRANSACTION

---

## THREADING RULES

- Tkinter UI must remain on main thread.
- Polling must run on background threads.
- Heartbeat must run on background threads.
- Background threads must not directly modify tkinter widgets.

---

## COMMAND SYSTEM RULES

Command lifecycle must be:
PENDING → RECEIVED → EXECUTED → FAILED

Each command may only execute once.

---

## FAILURE HANDLING RULES

- Application must not crash on Oracle disconnect.
- Reconnect retry interval: 5 seconds.
- Failed commands must be marked FAILED.

---

## MVP BOUNDARY

DO NOT ADD:
- remote desktop
- webcam
- AI monitoring
- streaming
- CBT system
- browser-based UI

Focus only on:
- Oracle authentication
- heartbeat
- monitoring
- polling
- lock/unlock
- logging
- reconnect

---

## SESSION RULES

- Each Oracle login must create its own Oracle session.
- Oracle sessions must not be shared between authenticated users.
- Connection pooling must not bypass Oracle privilege separation.
- Application identity must follow Oracle USER identity.