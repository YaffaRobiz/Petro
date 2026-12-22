# Petro — Personal Vehicle Management App

Petro is a simple personal web app for tracking your vehicles, fuel fill-ups, and maintenance history — all in one place.

## Features

- **Auth** — Secure sign up and login with email + password (Supabase Auth)
- **Vehicles** — Add and manage your vehicles (make, model, year, fuel type, license plate, odometer)
- **Fuel Logs** — Track fill-ups with date, odometer, liters, and cost. See cost per liter and running totals.
- **Maintenance Logs** — Log services (oil change, tires, brakes, etc.) with date, odometer, cost, and notes
- **Dashboard** — At-a-glance summary stats and a recent activity feed across all your vehicles

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 15 (App Router, TypeScript) |
| Styling | TailwindCSS |
| Backend / DB | Supabase (Auth + PostgreSQL + RLS) |
| Deployment | Vercel |

## Getting Started

### 1. Clone the repo

```bash
git clone https://github.com/YaffaRobiz/Petro.git
cd Petro
npm install
```

### 2. Set up Supabase

1. Create a project at [supabase.com](https://supabase.com)
2. Go to **SQL Editor** and run [`tests/supabase/migrations/20260501000000_initial_schema.sql`](tests/supabase/migrations/20260501000000_initial_schema.sql) to create the tables and RLS policies

### 3. Configure environment variables

Create a `.env.local` file in the project root:

```env
NEXT_PUBLIC_SUPABASE_URL=https://your-project-ref.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your-anon-key-here
```

Find both values in your Supabase project under **Settings → API**.

### 4. Run locally

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

## Tests

28 end-to-end tests cover login, vehicles, fuel logs, maintenance and the dashboard. They use Playwright and Pytest, and run on every push against a throwaway local Supabase, so they never touch real data.

- `tests/test_*.py` describe what should happen
- `tests/helpers.py` holds the test data and the page actions, so a changed screen is fixed in one place
- `tests/conftest.py` handles login and creates and deletes a test vehicle around each test

To run them yourself you need Docker, Node and Python. The commands are for macOS, Linux or Git Bash on Windows.

```bash
# 1. Start a local Supabase and point the app at it
npx supabase@3.7.0 start --workdir tests
npx supabase@3.7.0 status --workdir tests -o env   # shows API_URL and ANON_KEY
export NEXT_PUBLIC_SUPABASE_URL=http://127.0.0.1:54321
export NEXT_PUBLIC_SUPABASE_ANON_KEY=<ANON_KEY from above>
npm run build && npm start

# 2. In a second terminal, install the test tools
pip install -r tests/requirements.txt
python -m playwright install chromium

# 3. Sign up once at http://localhost:3000/signup, then run the tests
export TEST_USER_EMAIL=<email you signed up with>
export TEST_USER_PASSWORD=<its password>
pytest tests/ --base-url http://localhost:3000
```

Add `--headed --slowmo 300` to watch the browser. The test account must not have any vehicles of its own.

## Deploying to Vercel

1. Push the repo to GitHub
2. Import the project in [vercel.com](https://vercel.com)
3. Add the two environment variables (`NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_ANON_KEY`) in the Vercel project settings
4. Deploy
