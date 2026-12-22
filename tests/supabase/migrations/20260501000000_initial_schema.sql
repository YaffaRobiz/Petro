-- Tables used by the app. Every table is limited to its owner with row level security.

-- vehicles
create table if not exists vehicles (
  id                uuid primary key default gen_random_uuid(),
  user_id           uuid not null references auth.users(id) on delete cascade,
  make              text not null,
  model             text not null,
  year              integer not null,
  fuel_type         text not null default 'Petrol',
  nickname          text,
  license_plate     text not null,
  initial_odometer  integer not null default 0,
  created_at        timestamptz not null default now(),
  constraint vehicles_user_license_plate_unique unique (user_id, license_plate)
);
alter table vehicles enable row level security;
create policy "users can manage their own vehicles"
  on vehicles for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- fuel_logs
create table if not exists fuel_logs (
  id          uuid primary key default gen_random_uuid(),
  user_id     uuid not null references auth.users(id) on delete cascade,
  vehicle_id  uuid not null references vehicles(id) on delete cascade,
  date        date not null,
  odometer    integer not null,
  liters      numeric(8,2) not null,
  cost        numeric(8,2) not null,
  created_at  timestamptz not null default now()
);
alter table fuel_logs enable row level security;
create policy "users can manage their own fuel logs"
  on fuel_logs for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- maintenance_logs
create table if not exists maintenance_logs (
  id            uuid primary key default gen_random_uuid(),
  user_id       uuid not null references auth.users(id) on delete cascade,
  vehicle_id    uuid not null references vehicles(id) on delete cascade,
  date          date not null,
  odometer      integer not null,
  service_type  text not null,
  category      text,
  notes         text,
  cost          numeric(8,2) not null,
  created_at    timestamptz not null default now()
);
alter table maintenance_logs enable row level security;
create policy "users can manage their own maintenance logs"
  on maintenance_logs for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- service_tasks (planned services; completed_log_id is set once the service is logged)
create table if not exists service_tasks (
  id                 uuid primary key default gen_random_uuid(),
  user_id            uuid not null references auth.users(id) on delete cascade,
  vehicle_id         uuid not null references vehicles(id) on delete cascade,
  category           text not null,
  service_type       text,
  expected_odometer  integer,
  due_date           date,
  notes              text,
  completed_log_id   uuid references maintenance_logs(id) on delete set null,
  created_at         timestamptz not null default now()
);
alter table service_tasks enable row level security;
create policy "users can manage their own service tasks"
  on service_tasks for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
