# GZU Goods Removal

Great Zimbabwe University’s ICT team uses this application to record the transfer of equipment between campuses. New requests go to the Head of Department, then Asset Management. Source security confirms departure and destination security confirms arrival, which completes the request. Each step records the staff member, EC number, campus, and time. ICT and Asset Management can download completed transfers as a CSV.

## Run locally

Install [Git](https://git-scm.com/), [Python 3.12 or newer](https://www.python.org/downloads/), and [Node.js with npm](https://nodejs.org/). Use Node.js 22 or 24. Local development uses SQLite, so PostgreSQL is optional.

### 1. Clone and start Django

Open PowerShell and run these commands.

```powershell
git clone https://github.com/tfeadzwa/goodsremoval.git
cd goodsremoval
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
```

On macOS or Linux, use `python3 -m venv .venv` to create the environment and `.venv/bin/python` in place of `.\.venv\Scripts\python.exe` for the remaining commands.

### 2. Start Angular

Keep Django running. Open another terminal at the root of the cloned repository.

```powershell
cd ClientApp
npm ci --legacy-peer-deps
npm start
```

Open [the application](http://localhost:4200). Angular proxies API requests to Django on port 8000.

### 3. Create campus and staff records

1. Sign in to [Django administration](http://localhost:8000/admin/) with the username and password from `createsuperuser`.
2. Under **Organizations**, add at least two campuses. Under **Users**, create a Django user for each staff member and save a unique email address for each user.
3. Under **Employees**, attach a record to each staff user with an EC number, campus, and role. Set up an **ICT staff** user, a **Head of Department** user, an **Asset Management** user, and a **Campus Security** user at each campus to try the full workflow.
4. Open the Angular app and sign in with an employee’s email and password. Use the ICT account to submit a relocation, then sign in as each approver and security officer in turn. The ICT employee’s campus supplies the source campus. Security officers verify transfers at their own campus.

### Local database and email

To use PostgreSQL locally, set `DB_HOST`, `DB_PORT`, `DB_DATABASE_NAME`, `DB_USERNAME`, and `DB_PASSWORD` before running migrations. Existing workflow statuses are recognised. Legacy requests can have missing requester, quantity, completion time, and activity details. Completed legacy records with missing completion dates appear in unfiltered reports.

Password-reset messages print to the Django console locally. Set `GZU_REQUIRE_EMAIL_OTP=1` to also exercise sign-in codes locally.

## Production configuration

Use `Configurations.settings.settings_prod` and a PostgreSQL database. Configure `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, the PostgreSQL settings above, and `GZU_PUBLIC_APP_URL` with the HTTPS origin users open. Set `DJANGO_EMAIL_HOST`, `DJANGO_EMAIL_PORT`, `DJANGO_EMAIL_USER`, `DJANGO_EMAIL_PASSWORD`, and `DJANGO_FROM_EMAIL` for university SMTP. Production requires email verification codes at sign-in.

Build the container with `docker build -f Dockerfile.prod .`. Run `python manage.py migrate --settings=Configurations.settings.settings_prod` with the production database configuration before starting the new application version. Configure TLS at the reverse proxy. Set `DJANGO_TRUST_PROXY_TLS=1` only when that trusted proxy sets and overwrites the forwarded protocol header.

## GPS feed

The GlobalSat LT-20P communicates over LoRaWAN. Register the device with the university's network server and configure the gateway integration to decode its fix and forward it to the application. No gateway or hardware credentials ship with the project. [GlobalSat LT-20P development manual](https://www.cartft.com/support_db/support_files/Globalsat_LT-20_Development_Manual.pdf)

Set `GZU_TRACKING_FEED_TOKEN` on the Django service and supply the same token as `Authorization: Bearer <token>` from the gateway integration. Send a JSON request to `POST /api/assets/location` for each valid fix. Round coordinates to six decimal places and use an ISO 8601 timestamp with an explicit UTC offset.

```json
{
  "tracker_id": "example-tracker-01",
  "latitude": -20.100000,
  "longitude": 30.800000,
  "recorded_at": "2026-12-15T09:30:00+02:00"
}
```

Use the same tracker ID on the relocation form. Django accepts fixes only for in-transit requests and keeps the newest fix. The Tracking page refreshes every 30 seconds while open and uses the campus checkpoints when GPS is unavailable.

## Verify

Run `.\.venv\Scripts\python.exe manage.py test` in PowerShell, or `.venv/bin/python manage.py test` on macOS or Linux, to test the workflow, reporting, authentication, and GPS feed. Run `npm run build` from `ClientApp` to compile the production frontend.
