Plan Lab Monitor
Plan Lab Monitor

# SISTEM MONITORING LAB CLIENT-SERVER  - Integrated Lab Monitoring System

## Konsep Inti Proyek  

(Client-Server Oracle Based System)

Sistem monitoring dan pengendalian terminal laboratorium komputer berbasis arsitektur client-server dimana Oracle Database bertindak sebagai server utama yang menangani:

-   authentication
-   authorization
-   session
-   transaction
-   privilege
-   centralized data management

Desktop application bertindak sebagai terminal client yang terhubung langsung ke Oracle Database melalui jaringan.
  
---

## Project Goal

Membangun sistem internal laboratorium komputer yang memungkinkan administrator memonitor dan mengendalikan terminal client secara terpusat menggunakan mekanisme native Oracle client-server.

Sistem harus menunjukkan implementasi nyata konsep:

-   Oracle USER
-   Oracle ROLE
-   Oracle PRIVILEGE
-   Oracle SESSION
-   Oracle TRANSACTION
-   multi-client database access

Bukan sekadar CRUD web berbasis database.

Selain itu sistem juga harus:

-   multi-client
-   centralized
-   online
-   berbasis Oracle Database
-   mendukung deployment internet
-   dapat diuji secara remote oleh dosen

---
## SYSTEM CHARACTERISTICS
Sistem bersifat:

✅ desktop client-server  
✅ centralized database  
✅ Oracle-oriented architecture  
✅ multi-user concurrent system  
✅ role-based privilege via Oracle  
✅ remote accessible  
✅ LAN/internet deployable

---


## CORE ARCHITECTURE

```
[Admin Desktop Client]
            ↓
     Oracle Database Server
            ↑
[Student Desktop Client]
```
### Penjelasan:
Oracle Database bertindak sebagai server utama sistem.

Seluruh desktop client terhubung langsung ke Oracle Database menggunakan python-oracledb.

Tidak terdapat backend web application sebagai authentication authority maupun business authority.

Desktop application bertindak sebagai thin operational client.

---

## Stack Teknologi

| Komponen | Pilihan |
|--|--|
| Admin Client | Python tkinter |
| Student Client | Python tkinter |
| Database Server | Oracle Database |
| Oracle Driver | python-oracledb |
| Deployment | LAN / Oracle Cloud |
| Communication | Native Oracle Connection |
| Packaging | PyInstaller |

### Penjelasan:
- Proyek ditugaskan untuk bisa ditawarkan kepada perusahaan / industri beneran. Setelah kawan2 saya ada yang presentasi hasil web berdatabase oracle mereka, dosen kami berkomentar bahwa inti matkul kami bukan web, tapi client-server nya, dan web berdatabase tidak memenuhi itu. Dia mencontohkan misalnya kasir indomaret yang tidak perlu role ala website untuk membentuk user (karena di oracle sudah ada USER, SCHEMA, ROLE, PRIVILEGE, SESSION, dst). Maka bukan:
```text  
  
tbl_user  
  
- username  
  
- password  
  
- role  
  
```
Lalu oracle hanya menjadi tempat penyimpanan tabel seperti diatas sedangkan sisanya diatur logika CRUD Website
Tetapi:
```sql  
  
CREATE USER client1 IDENTIFIED BY xxx;  
  
GRANT CONNECT TO client1;  
  
```
Sehingga autentikasi dilakukan DBMS, hak akses diatur DBMS, keamanan ditangani server. Ini jauh lebih “client-server oriented”.

- Meskipun sistem ini memiliki cakupan yang berfungsi pada sistem LAN/Local, tetapi di sisi lain dosen nya juga bilang, beliau musti bisa akses sendiri / lihat (ini maksudnya berarti dosen tersebut mengakses dari device nya juga, bukan dari device kita, dan dia akses di belakang kita untuk penilaian, jadi bukan kita demo kan).  Sehingga butuh deployment berbentuk hosting agar Dosen dapat menguji sistem dari device berbeda menggunakan desktop client

---

## AUTHENTICATION MODEL

### IMPORTANT PRINCIPLE

Autentikasi TIDAK dilakukan oleh aplikasi.

Autentikasi dilakukan langsung oleh Oracle DBMS.

### User Management
Setiap client/user sistem direpresentasikan sebagai Oracle USER.

Contoh:

```
CREATE USER admin_lab IDENTIFIED BY admin123;
CREATE USER client_pc01 IDENTIFIED BY pc01;
CREATE USER client_pc02 IDENTIFIED BY pc02;
```

### Lore Management

Role ditangani Oracle.

Contoh:

```
CREATE ROLE admin_role;
CREATE ROLE client_role;
```

### Privilege Management

Privilege diberikan langsung oleh Oracle.

Contoh:

```
GRANT SELECT, INSERT, UPDATEON client_statusTO client_role;
GRANT SELECT, INSERT, UPDATE, DELETEON command_queueTO admin_role;
```

---

## LOGIN FLOW

```
Desktop App
↓
Input Oracle Username
↓
Input Oracle Password
↓
Connect to Oracle Database
↓
Oracle validates authentication
↓
Connection session established
```

Jika login gagal:

```
ORA-01017 invalid username/password
```
Connection session Oracle yang berhasil dianggap sebagai authenticated active client session.

---

## Cakupan Sistem

### Fitur-Fitur:

### Admin Features

-   login admin
-   melihat daftar terminal/client
-   melihat status online/offline client
-   melihat last heartbeat
-   lock terminal client
-   unlock terminal client
-   membuka sesi laboratorium
-   menutup sesi laboratorium
-   melihat activity log
-   melihat session aktif
- melihat command executions
- melihat disconnect event


### User Client Features

- Oracle Authentication (Client login menggunakan Oracle USER)
-   heartbeat berkala ke server
-   polling command dari server
-   menerima command lock/unlock
-   menampilkan status terminal
-   logout/disconnect


### Oracle Server Features

- session management
- heartbeat data management
- command queue management
- activity logging
- privilege enforcement
- transaction management
- centralized multi-client coordination


### Database Features

- Oracle bukan hanya storage
- Oracle adalah core server system.


#### TABLE: lab_client_status

Purpose:  
Menyimpan status terminal.

Columns:
```
client_idclient_name
statuslast_heartbeat
session_status
ip_address
```

#### TABLE: lab_command_queue

Purpose:  
Menyimpan command dari admin.

Columns:

```
command_id
target_client
command_type
command_status
created_at
executed_at
```

Example command_type:

```
LOCKUNLOCKSTART_SESSIONEND_SESSION
```

#### TABLE: lab_activity_logs

Purpose:  
Menyimpan log aktivitas sistem.

Columns:

```
log_idclient_idactivity_typedescriptioncreated_at
```

#### TABLE: lab_sessions

Purpose:  
Menyimpan sesi laboratorium.

Columns:

```
session_idclient_idsession_statusstarted_atended_at
```

## ORACLE FEATURES UTILIZATION

Sistem harus memanfaatkan fitur native Oracle.

### ORACLE USER

Untuk autentikasi client.

### ORACLE ROLE

Untuk authorization.

### ORACLE PRIVILEGE

Untuk pembatasan akses tabel dan operasi.

### ORACLE SESSION

Untuk monitoring koneksi aktif.

Example:

```
SELECT username, statusFROM v$session;
```

### ORACLE TRANSACTION

Digunakan pada:

-   command execution
-   session management
-   logging

Example:

```
BEGIN  INSERT INTO activity_logs(...);  UPDATE client_status(...);COMMIT;
```
### ORACLE PROCEDURE

Digunakan untuk operasi sistem.

Example:

```
CREATE OR REPLACE PROCEDURE lock_client(    p_client_id VARCHAR2)ASBEGIN    INSERT INTO command_queue(...);END;
```
### ORACLE TRIGGER

Digunakan untuk logging otomatis.

Example:

```
CREATE TRIGGER trg_log_commandAFTER INSERT ON command_queue...
```

## SYSTEM FLOW

### CLIENT STARTUP FLOW

```
CLIENT START
↓
Input Oracle Credential
↓
Oracle Authentication
↓
Session Created
↓
Client Status Registered
↓
Heartbeat Loop Started
↓
Command Polling Started
```
### HEARTBEAT FLOW

Setiap 5 detik:

```
UPDATE client_statusSET last_heartbeat = CURRENT_TIMESTAMP,    status = 'ONLINE'WHERE client_id = 'PC01';
```
### OFFLINE DETECTION

Jika heartbeat timeout:

```
status = OFFLINE
```

### COMMAND FLOW

#### Admin Action

```
ADMIN CLICK LOCK CLIENT
```

Application executes:

```
INSERT INTO command_queue(    target_client,    command_type)VALUES(    'PC01',    'LOCK');
```
#### Client Polling

Client periodically executes:

```
SELECT *FROM command_queueWHERE target_client='PC01'AND command_status='PENDING';
```

#### Client Execution

If LOCK command exists:

-   display fullscreen lock screen
-   update command status

Example:

```
UPDATE command_queueSET command_status='EXECUTED'WHERE command_id=...;
```
## LOCK SCREEN BEHAVIOR

Lock hanya simulasi aplikasi.

Bukan OS-level security.

Client displays:

```
TERMINAL LOCKED BY ADMINISTRATOR
```

Fullscreen tkinter window cukup.

## ADMIN DASHBOARD REQUIREMENTS

Admin dashboard harus menampilkan:

|Feature|Requirement|
|---|---|
|terminal list|yes|
|online/offline status|yes|
|last heartbeat|yes|
|active session|yes|
|command buttons|yes|
|activity logs|yes|

## CLIENT REQUIREMENTS

Client harus:

✅ connect langsung ke Oracle  
✅ authenticate via Oracle USER  
✅ maintain heartbeat  
✅ poll command periodically  
✅ reconnect automatically  
✅ execute lock/unlock simulation

## DEPLOYMENT REQUIREMENTS

Sistem harus mendukung:

-   LAN deployment
-   internet deployment
-   centralized Oracle server
-   multi-client concurrent access

Sistem harus mendukung deployment menggunakan Oracle Database yang dapat diakses melalui jaringan LAN maupun internet.

Admin dan client desktop application harus dapat terhubung ke Oracle Database dari device berbeda menggunakan kredensial Oracle USER masing-masing.

Dosen harus dapat menguji sistem secara remote menggunakan desktop client executable yang telah dipackage.

## EXCLUDED FEATURES

Sistem TIDAK mencakup:

-   web CRUD system
-   browser-based operation
-   remote desktop
-   screen streaming
-   webcam monitoring
-   AI monitoring
-   internet filtering
-   process injection
-   kernel-level control

## MVP DEFINITION

Sistem dianggap selesai minimal jika:

✅ Oracle authentication works  
✅ Oracle role privilege works  
✅ multi-client connection works  
✅ terminal monitoring works  
✅ heartbeat works  
✅ command polling works  
✅ lock/unlock works  
✅ Oracle session visible  
✅ activity logging works

## ENGINEERING PRIORITY

Priority utama:

```
ORACLE IS THE SERVER AUTHORITY```
```

Sistem harus menunjukkan bahwa:

-   Oracle bertindak sebagai server utama
-   desktop app bertindak sebagai client
-   autentikasi ditangani DBMS
-   privilege ditangani DBMS
-   session ditangani DBMS
-   komunikasi dilakukan antar client dan Oracle server

Bukan sekadar aplikasi CRUD yang menggunakan Oracle sebagai storage.

## CLIENT COMMUNICATION MODEL

Seluruh komunikasi sistem dilakukan melalui koneksi langsung ke Oracle Database.

Client tidak saling berkomunikasi secara peer-to-peer.

Command routing dilakukan melalui tabel database dan Oracle transaction system.

Admin client:
- insert command
- monitor session
- monitor status

Student client:
- polling command
- update heartbeat
- execute command simulation

Oracle Database bertindak sebagai centralized coordination server.

## COMMAND LIFECYCLE

Setiap command memiliki lifecycle berikut:
```
PENDING
↓
RECEIVED
↓
EXECUTED
↓
FAILED
```
Rules:
- setiap command hanya boleh dieksekusi sekali
- client hanya boleh membaca command miliknya
- seluruh perubahan status command wajib logging

## THREADING ARCHITECTURE

Desktop application menggunakan multi-threaded architecture.

Main Thread:
- tkinter UI
- rendering
- user interaction

Background Threads:
- heartbeat loop
- command polling
- reconnect monitoring

Background thread tidak diperbolehkan memodifikasi tkinter widget secara langsung.

Inter-thread communication dilakukan menggunakan queue dan tkinter after().

## FAILURE RECOVERY

Jika koneksi Oracle terputus:

- aplikasi tidak boleh crash
- reconnect dilakukan otomatis setiap 5 detik
- heartbeat loop harus dipulihkan setelah reconnect
- command polling harus dipulihkan setelah reconnect
- disconnect event wajib logging

## ANTI-CRUD PRINCIPLE

Sistem ini bukan web CRUD application yang menggunakan Oracle hanya sebagai storage database.

Oracle Database bertindak sebagai:
- authentication authority
- authorization authority
- session authority
- transaction authority
- centralized coordination server

Desktop application bertindak sebagai thin client yang terhubung langsung ke Oracle Database.


SISTEM MONITORING LAB CLIENT-SERVER - Integrated Lab Monitoring System
Konsep Inti Proyek
(Client-Server Oracle Based System)

Sistem monitoring dan pengendalian terminal laboratorium komputer berbasis arsitektur client-server dimana Oracle Database bertindak sebagai server utama yang menangani:

authentication
authorization
session
transaction
privilege
centralized data management
Desktop application bertindak sebagai terminal client yang terhubung langsung ke Oracle Database melalui jaringan.

Project Goal
Membangun sistem internal laboratorium komputer yang memungkinkan administrator memonitor dan mengendalikan terminal client secara terpusat menggunakan mekanisme native Oracle client-server.

Sistem harus menunjukkan implementasi nyata konsep:

Oracle USER
Oracle ROLE
Oracle PRIVILEGE
Oracle SESSION
Oracle TRANSACTION
multi-client database access
Bukan sekadar CRUD web berbasis database.

Selain itu sistem juga harus:

multi-client
centralized
online
berbasis Oracle Database
mendukung deployment internet
dapat diuji secara remote oleh dosen
SYSTEM CHARACTERISTICS
Sistem bersifat:

✅ desktop client-server
✅ centralized database
✅ Oracle-oriented architecture
✅ multi-user concurrent system
✅ role-based privilege via Oracle
✅ remote accessible
✅ LAN/internet deployable

CORE ARCHITECTURE
[Admin Desktop Client]
            ↓
     Oracle Database Server
            ↑
[Student Desktop Client]
Penjelasan:
Oracle Database bertindak sebagai server utama sistem.

Seluruh desktop client terhubung langsung ke Oracle Database menggunakan python-oracledb.

Tidak terdapat backend web application sebagai authentication authority maupun business authority.

Desktop application bertindak sebagai thin operational client.

Stack Teknologi
Komponen	Pilihan
Admin Client	Python tkinter
Student Client	Python tkinter
Database Server	Oracle Database
Oracle Driver	python-oracledb
Deployment	LAN / Oracle Cloud
Communication	Native Oracle Connection
Packaging	PyInstaller
Penjelasan:
Proyek ditugaskan untuk bisa ditawarkan kepada perusahaan / industri beneran. Setelah kawan2 saya ada yang presentasi hasil web berdatabase oracle mereka, dosen kami berkomentar bahwa inti matkul kami bukan web, tapi client-server nya, dan web berdatabase tidak memenuhi itu. Dia mencontohkan misalnya kasir indomaret yang tidak perlu role ala website untuk membentuk user (karena di oracle sudah ada USER, SCHEMA, ROLE, PRIVILEGE, SESSION, dst). Maka bukan:
  
tbl_user  
  
- username  
  
- password  
  
- role  
  
Lalu oracle hanya menjadi tempat penyimpanan tabel seperti diatas sedangkan sisanya diatur logika CRUD Website
Tetapi:

  
CREATE USER client1 IDENTIFIED BY xxx;  
  
GRANT CONNECT TO client1;  
  
Sehingga autentikasi dilakukan DBMS, hak akses diatur DBMS, keamanan ditangani server. Ini jauh lebih “client-server oriented”.

Meskipun sistem ini memiliki cakupan yang berfungsi pada sistem LAN/Local, tetapi di sisi lain dosen nya juga bilang, beliau musti bisa akses sendiri / lihat (ini maksudnya berarti dosen tersebut mengakses dari device nya juga, bukan dari device kita, dan dia akses di belakang kita untuk penilaian, jadi bukan kita demo kan). Sehingga butuh deployment berbentuk hosting agar Dosen dapat menguji sistem dari device berbeda menggunakan desktop client
AUTHENTICATION MODEL
IMPORTANT PRINCIPLE
Autentikasi TIDAK dilakukan oleh aplikasi.

Autentikasi dilakukan langsung oleh Oracle DBMS.

User Management
Setiap client/user sistem direpresentasikan sebagai Oracle USER.

Contoh:

CREATE USER admin_lab IDENTIFIED BY admin123;
CREATE USER client_pc01 IDENTIFIED BY pc01;
CREATE USER client_pc02 IDENTIFIED BY pc02;
Lore Management
Role ditangani Oracle.

Contoh:

CREATE ROLE admin_role;
CREATE ROLE client_role;
Privilege Management
Privilege diberikan langsung oleh Oracle.

Contoh:

GRANT SELECT, INSERT, UPDATEON client_statusTO client_role;
GRANT SELECT, INSERT, UPDATE, DELETEON command_queueTO admin_role;
LOGIN FLOW
Desktop App
↓
Input Oracle Username
↓
Input Oracle Password
↓
Connect to Oracle Database
↓
Oracle validates authentication
↓
Connection session established
Jika login gagal:

ORA-01017 invalid username/password
Connection session Oracle yang berhasil dianggap sebagai authenticated active client session.

Cakupan Sistem
Fitur-Fitur:
Admin Features
login admin
melihat daftar terminal/client
melihat status online/offline client
melihat last heartbeat
lock terminal client
unlock terminal client
membuka sesi laboratorium
menutup sesi laboratorium
melihat activity log
melihat session aktif
melihat command executions
melihat disconnect event
User Client Features
Oracle Authentication (Client login menggunakan Oracle USER)
heartbeat berkala ke server
polling command dari server
menerima command lock/unlock
menampilkan status terminal
logout/disconnect
Oracle Server Features
session management
heartbeat data management
command queue management
activity logging
privilege enforcement
transaction management
centralized multi-client coordination
Database Features
Oracle bukan hanya storage
Oracle adalah core server system.
TABLE: lab_client_status
Purpose:
Menyimpan status terminal.

Columns:

client_idclient_name
statuslast_heartbeat
session_status
ip_address
TABLE: lab_command_queue
Purpose:
Menyimpan command dari admin.

Columns:

command_id
target_client
command_type
command_status
created_at
executed_at
Example command_type:

LOCKUNLOCKSTART_SESSIONEND_SESSION
TABLE: lab_activity_logs
Purpose:
Menyimpan log aktivitas sistem.

Columns:

log_idclient_idactivity_typedescriptioncreated_at
TABLE: lab_sessions
Purpose:
Menyimpan sesi laboratorium.

Columns:

session_idclient_idsession_statusstarted_atended_at
ORACLE FEATURES UTILIZATION
Sistem harus memanfaatkan fitur native Oracle.

ORACLE USER
Untuk autentikasi client.

ORACLE ROLE
Untuk authorization.

ORACLE PRIVILEGE
Untuk pembatasan akses tabel dan operasi.

ORACLE SESSION
Untuk monitoring koneksi aktif.

Example:

SELECT username, statusFROM v$session;
ORACLE TRANSACTION
Digunakan pada:

command execution
session management
logging
Example:

BEGIN  INSERT INTO activity_logs(...);  UPDATE client_status(...);COMMIT;
ORACLE PROCEDURE
Digunakan untuk operasi sistem.

Example:

CREATE OR REPLACE PROCEDURE lock_client(    p_client_id VARCHAR2)ASBEGIN    INSERT INTO command_queue(...);END;
ORACLE TRIGGER
Digunakan untuk logging otomatis.

Example:

CREATE TRIGGER trg_log_commandAFTER INSERT ON command_queue...
SYSTEM FLOW
CLIENT STARTUP FLOW
CLIENT START
↓
Input Oracle Credential
↓
Oracle Authentication
↓
Session Created
↓
Client Status Registered
↓
Heartbeat Loop Started
↓
Command Polling Started
HEARTBEAT FLOW
Setiap 5 detik:

UPDATE client_statusSET last_heartbeat = CURRENT_TIMESTAMP,    status = 'ONLINE'WHERE client_id = 'PC01';
OFFLINE DETECTION
Jika heartbeat timeout:

status = OFFLINE
COMMAND FLOW
Admin Action
ADMIN CLICK LOCK CLIENT
Application executes:

INSERT INTO command_queue(    target_client,    command_type)VALUES(    'PC01',    'LOCK');
Client Polling
Client periodically executes:

SELECT *FROM command_queueWHERE target_client='PC01'AND command_status='PENDING';
Client Execution
If LOCK command exists:

display fullscreen lock screen
update command status
Example:

UPDATE command_queueSET command_status='EXECUTED'WHERE command_id=...;
LOCK SCREEN BEHAVIOR
Lock hanya simulasi aplikasi.

Bukan OS-level security.

Client displays:

TERMINAL LOCKED BY ADMINISTRATOR
Fullscreen tkinter window cukup.

ADMIN DASHBOARD REQUIREMENTS
Admin dashboard harus menampilkan:

Feature	Requirement
terminal list	yes
online/offline status	yes
last heartbeat	yes
active session	yes
command buttons	yes
activity logs	yes
CLIENT REQUIREMENTS
Client harus:

✅ connect langsung ke Oracle
✅ authenticate via Oracle USER
✅ maintain heartbeat
✅ poll command periodically
✅ reconnect automatically
✅ execute lock/unlock simulation

DEPLOYMENT REQUIREMENTS
Sistem harus mendukung:

LAN deployment
internet deployment
centralized Oracle server
multi-client concurrent access
Sistem harus mendukung deployment menggunakan Oracle Database yang dapat diakses melalui jaringan LAN maupun internet.

Admin dan client desktop application harus dapat terhubung ke Oracle Database dari device berbeda menggunakan kredensial Oracle USER masing-masing.

Dosen harus dapat menguji sistem secara remote menggunakan desktop client executable yang telah dipackage.

EXCLUDED FEATURES
Sistem TIDAK mencakup:

web CRUD system
browser-based operation
remote desktop
screen streaming
webcam monitoring
AI monitoring
internet filtering
process injection
kernel-level control
MVP DEFINITION
Sistem dianggap selesai minimal jika:

✅ Oracle authentication works
✅ Oracle role privilege works
✅ multi-client connection works
✅ terminal monitoring works
✅ heartbeat works
✅ command polling works
✅ lock/unlock works
✅ Oracle session visible
✅ activity logging works

ENGINEERING PRIORITY
Priority utama:

ORACLE IS THE SERVER AUTHORITY```
Sistem harus menunjukkan bahwa:

Oracle bertindak sebagai server utama
desktop app bertindak sebagai client
autentikasi ditangani DBMS
privilege ditangani DBMS
session ditangani DBMS
komunikasi dilakukan antar client dan Oracle server
Bukan sekadar aplikasi CRUD yang menggunakan Oracle sebagai storage.

CLIENT COMMUNICATION MODEL
Seluruh komunikasi sistem dilakukan melalui koneksi langsung ke Oracle Database.

Client tidak saling berkomunikasi secara peer-to-peer.

Command routing dilakukan melalui tabel database dan Oracle transaction system.

Admin client:

insert command
monitor session
monitor status
Student client:

polling command
update heartbeat
execute command simulation
Oracle Database bertindak sebagai centralized coordination server.

COMMAND LIFECYCLE
Setiap command memiliki lifecycle berikut:

PENDING
↓
RECEIVED
↓
EXECUTED
↓
FAILED
Rules:

setiap command hanya boleh dieksekusi sekali
client hanya boleh membaca command miliknya
seluruh perubahan status command wajib logging
THREADING ARCHITECTURE
Desktop application menggunakan multi-threaded architecture.

Main Thread:

tkinter UI
rendering
user interaction
Background Threads:

heartbeat loop
command polling
reconnect monitoring
Background thread tidak diperbolehkan memodifikasi tkinter widget secara langsung.

Inter-thread communication dilakukan menggunakan queue dan tkinter after().

FAILURE RECOVERY
Jika koneksi Oracle terputus:

aplikasi tidak boleh crash
reconnect dilakukan otomatis setiap 5 detik
heartbeat loop harus dipulihkan setelah reconnect
command polling harus dipulihkan setelah reconnect
disconnect event wajib logging
ANTI-CRUD PRINCIPLE
Sistem ini bukan web CRUD application yang menggunakan Oracle hanya sebagai storage database.

Oracle Database bertindak sebagai:

authentication authority
authorization authority
session authority
transaction authority
centralized coordination server
Desktop application bertindak sebagai thin client yang terhubung langsung ke Oracle Database.


```
/admin_client
/student_client
/shared
/sql
/docs
```

## Penjelasan Struktur

----------

### /admin_client

Khusus aplikasi administrator.

Tidak bercampur dengan logic client terminal.

----------

### /student_client

Khusus terminal laboratorium.

Karena behavior-nya berbeda.

----------

### /shared

Code reusable bersama:

-   config
-   logger
-   helper Oracle
-   reconnect utility

Ini mencegah duplicate code.

----------

### /sql

SANGAT penting.

Karena ini proyek Oracle-oriented.

Semua logic Oracle dipisah jelas.

----------

### /docs

Penting untuk:

-   dosen
-   dokumentasi deployment
-   penjelasan arsitektur
-   konstitusi dan rule selama pengembangan

----------

### /logs

Untuk debugging local.

----------

### requirements.txt

Dependency Python.

----------

### .env

Konfigurasi deployment.

----------

## Kesimpulan Project Structure

✅ clean  
✅ scalable  
✅ Oracle-oriented  
✅ mudah dipahami AI  
✅ mudah dipresentasikan

---

# DATABASE OWNERSHIP ARCHITECTURE

SYSTEM
│
└── LAB_CORE
        │
        ├── TABLES
        ├── PROCEDURES
        ├── TRIGGERS
        └── SCHEDULER JOBS

## USER TYPES

----------

### A. SCHEMA OWNER

```
LAB_CORE
```

Tugas:

-   memiliki tabel
-   memiliki procedure
-   memiliki trigger
-   memiliki scheduler job

----------

### B. ADMIN USERS

Contoh:

```
ADMIN_LAB
```

Role:

```
admin_role
```

Privilege:

-   monitor client
-   insert command
-   read logs

----------

### C. CLIENT USERS

Contoh:

```
CLIENT_PC01CLIENT_PC02CLIENT_PC03
```

Role:

```
client_role
```

Privilege:

-   update own heartbeat
-   read own command
-   update command execution

----------

## Kenapa Ini Penting?

Karena sekarang:

-   Oracle benar-benar mengatur access
-   privilege tidak diatur aplikasi
-   session benar-benar Oracle session

Ini sangat sesuai arah dosen.

----------

## Role Design Final

----------

### admin_role

Boleh:

```
SELECT client_statusINSERT command_queueSELECT activity_logs
```

----------

### client_role

Boleh:

```
UPDATE own heartbeatSELECT own commandUPDATE own command status
```

----------

## Dan Ini Penting: JANGAN gunakan SYSTEM untuk aplikasi.

Karena:

-   buruk secara enterprise
-   privilege terlalu besar
-   dosen kemungkinan tidak suka

----------

## Kesimpulan Ownership Architecture

✅ sangat Oracle-native  
✅ enterprise-like  
✅ akademik kuat  
✅ benar secara DBMS philosophy

# Runtime Architecture

(yang menentukan bagaimana sistem berjalan secara teknis)

|Bagian|Fungsi|
|---|---|
|Threading Architecture|pembagian proses paralel|
|Polling Architecture|cara client membaca command|
|Reconnect Strategy|recovery koneksi|
|Command Lifecycle|status command|

## THREADING ARCHITECTURE

### STUDENT CLIENT

```
MAIN UI THREAD
│
├── Heartbeat Thread
│
├── Command Polling Thread
│
└── Reconnect Monitor Thread
```

#### Penjelasan

##### MAIN UI THREAD

Tugas:

-   render tkinter
-   lock screen
-   status display
-   user interaction

RULE:  
❌ tidak boleh blocking query Oracle panjang

##### HEARTBEAT THREAD

Loop tiap 5 detik:

```
UPDATE client_statusSET ...
```

##### COMMAND POLLING THREAD

Loop tiap 3 detik:

```
SELECT *FROM command_queueWHERE ...
```

##### RECONNECT MONITOR THREAD

Memastikan:

-   connection alive
-   reconnect jika disconnect

##### Kenapa Dipisah?

Karena kalau digabung:

-   UI freeze
-   heartbeat delay
-   polling delay

### ADMIN CLIENT THREAD MODEL

```
MAIN UI THREAD
│
├── Client Monitoring Thread
│
└── Activity Refresh Thread
```

### Penjelasan

#### Client Monitoring Thread

Refresh:

-   online/offline
-   heartbeat
-   session

#### Activity Refresh Thread

Refresh:

-   logs
-   command status
---

### THREAD COMMUNICATION RULE

Background thread:  
❌ tidak boleh update tkinter langsung.

Harus lewat:

```
queue.Queue()
```

atau:

```
root.after()
```

## POLLING ARCHITECTURE

|Task|Interval|
|---|---|
|heartbeat|5 detik|
|command polling|3 detik|
|reconnect retry|5 detik|
|admin refresh|5 detik|

### POLLING FLOW
```
Client
↓
SELECT pending commands
↓
If exists:
    execute
↓
UPDATE command status
```
### QUERY RULE
Polling harus:
```
WHERE target_client = :client_id
AND command_status = 'PENDING'
```
Command harus:
ordered by created_at
Jadi:
```
ORDER BY created_at ASC
```
---

## RECONNECT STRATEGY

### RECONNECT FLOW
```
Connection Lost
↓
Set local status = DISCONNECTED
↓
Try reconnect every 5 seconds
↓
If success:
    resume heartbeat
    resume polling
```
### RULES
#### Jika Oracle disconnect:
Client:

-   jangan crash
-   jangan exit otomatis

#### Jika reconnect gagal:
Tetap retry.

#### Jika reconnect berhasil:
Lanjut normal.

## COMMAND LIFECYCLE ARCHITECTURE

### FINAL COMMAND STATUS
```
PENDING
↓
RECEIVED
↓
EXECUTED
↓
FAILED
```
### PENJELASAN
#### PENDING
Baru dibuat admin.

#### RECEIVED
Sudah dibaca client.

#### EXECUTED
Berhasil dijalankan.

#### FAILED
Eksekusi gagal.

### COMMAND EXECUTION FLOW
```
Admin insert command
↓
PENDING
↓
Client polling
↓
RECEIVED
↓
Execute action
↓
EXECUTED / FAILED
```
### DUPLICATE EXECUTION POLICY
Rule:
```
One command can only be executed once.
```
### FAILED RETRY POLICY
Untuk MVP:
```
NO AUTO RETRY
```
### COMMAND EXPIRATION POLICY
Untuk MVP:
```
NO EXPIRATION
```
---
## OFFLINE DETECTION ARCHITECTURE

### SIAPA YANG DETECT OFFLINE?
```
Oracle Scheduler Job.
```
### FLOW
Setiap 1 menit:
```
DBMS_SCHEDULER
```
cek:
```
last_heartbeat
```
Jika timeout:
```
status = OFFLINE
```

# ORACLE NATIVE RUNTIME ARCHITECTURE

Di tahap ini kita menentukan:

> logic apa saja yang dijalankan langsung oleh Oracle DBMS.

|Bagian|Fungsi|
|---|---|
|Stored Procedures|operasi sistem|
|Triggers|automation|
|Scheduler Jobs|background task Oracle|
|Views|controlled access|
|Transaction Boundaries|konsistensi data|

## STORED PROCEDURE ARCHITECTURE

### PRINCIPLE

Aplikasi desktop:  
❌ jangan langsung banyak manipulasi tabel.

Sebisa mungkin:
```
Desktop Client
↓
CALL PROCEDURE
↓
Oracle handles logic
```
## PROCEDURES WAJIB

### register_client_status
Purpose:  
registrasi client saat startup.
#### Input
```
client_id
client_name
ip_address
```
#### Procedure Logic
```
IF client exists:
    update status
ELSE:
    insert new client
```
### send_heartbeat

Purpose:  
update heartbeat client.
#### Input
```
client_id
```
#### Procedure Logic
```
UPDATE client_status
SET:
    last_heartbeat
    status='ONLINE'
```
### create_command

Purpose:  
admin membuat command.
#### Input
```
target_client
command_type
```
#### Procedure Logic
```
INSERT INTO command_queue
```
### fetch_pending_commands
Purpose:  
client membaca command.
#### Input
```
client_id
```
#### Procedure Logic
```
pending commands
```
### mark_command_received

Purpose:  
ubah status command.

### mark_command_executed

Purpose:  
ubah status command selesai.

### write_activity_log

Purpose:  
centralized logging.

---

## TRIGGER ARCHITECTURE

### trg_log_command_insert

Trigger saat command dibuat.
Purpose:
Auto insert log:
```
"LOCK command sent to PC01"
```
### trg_log_client_disconnect
Saat status berubah:
```
ONLINE → OFFLINE
```
Auto logging.

### trg_log_session_change
Saat:
-   session dimulai
-   session selesai
---

## ORACLE SCHEDULER ARCHITECTURE

### Gunakan:
```
DBMS_SCHEDULER
```
### offline_detection_job
Interval:  
1 menit.
 Logic:
```
IF last_heartbeat older than 15 sec:    set OFFLINE
```
---
## VIEW ARCHITECTURE
### PRINCIPLE
Client:  
❌ jangan akses tabel mentah langsung.
Gunakan VIEW:

### v_client_monitoring
Menampilkan:
-   online status
-   heartbeat
-   session
Untuk admin dashboard.

### v_pending_commands

Client hanya melihat command miliknya sendiri.

---

## TRANSACTION BOUNDARY ARCHITECTURE

### PRINCIPLE
Semua operasi penting adalah transactional.
Operasi yang harus transactional:

#### Command execution
```
read command
↓
mark received
↓
execute
↓
mark executed
↓
log activity
```
#### Session start/end
#### Heartbeat update
#### Logging

### FINAL POLICY
Gunakan:
```
COMMIT
```
setelah operasi sukses.
Gunakan:
```
ROLLBACK
```
jika gagal.

---

## PRIVILEGE BOUNDARY ARCHITECTURE

### admin_role
Boleh:
✅ monitoring view  
✅ create command  
✅ read logs  
✅ manage session

### client_role
Boleh:
✅ heartbeat  
✅ read own commands  
✅ update own execution status

### client_role TIDAK boleh:
❌ lihat command client lain  
❌ delete log  
❌ manipulate admin data

# DEPLOYMENT STRATEGY

## Tujuan Deployment

✅ dosen bisa test sendiri  
✅ client bisa connect internet  
✅ tetap client-server Oracle  
✅ gratis/murah  
✅ tidak terlalu rumit DevOps

|Komponen|Deployment|
|---|---|
|Oracle Database|[Oracle Cloud Free Tier](https://www.oracle.com/cloud/free/?utm_source=chatgpt.com)|
|Admin App|packaged .exe|
|Student Client|packaged .exe|
|Packaging Tool|PyInstaller|

## Kenapa Oracle Cloud Free Tier?

Karena:

✅ Oracle asli  
✅ sangat cocok mata kuliah  
✅ free  
✅ online 24 jam  
✅ dosen bisa akses kapan saja  
✅ client-server sungguhan

## Deployment Flow

```
Student Client EXE
        ↓ internet
Oracle Cloud Database
        ↑
Admin Client EXE
```

## Packaging Strategy

Gunakan:

PyInstaller

untuk menghasilkan:

```
admin_client.exestudent_client.exe
```

## Jadi Dosen Tinggal:

```
1. download exe
2. 2. run
3. 3. login Oracle
4. 4. test system
```

## Connection Strategy

Gunakan:

### python-oracledb Thin Mode

Karena:

-   mudah deploy
-   tidak perlu Oracle Instant Client besar
-   cocok untuk packaged exe

----------

## File Config Deployment

Gunakan `.env`

Contoh:

```
DB_HOST=DB_PORT=DB_SERVICE=
```

----------

## Kenapa Ini Penting?

Karena:

-   gampang pindah server
-   gampang demo
-   gampang deployment ulang