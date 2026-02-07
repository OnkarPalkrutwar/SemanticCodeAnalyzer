-- Enable UUID extension
create extension if not exists "uuid-ossp";

-- Create profiles table
create table public.profiles (
  id uuid references auth.users not null primary key,
  full_name text,
  created_at timestamp with time zone default timezone('utc'::text, now()) not null
);

-- Turn on RLS for profiles
alter table public.profiles enable row level security;

-- Profiles policies
create policy "Public profiles are viewable by everyone."
  on profiles for select
  using ( true );

create policy "Users can insert their own profile."
  on profiles for insert
  with check ( auth.uid() = id );

create policy "Users can update own profile."
  on profiles for update
  using ( auth.uid() = id );

-- Create expenses table
create table public.expenses (
  id uuid default uuid_generate_v4() primary key,
  user_id uuid references auth.users not null,
  amount numeric not null,
  category text not null,
  description text,
  payment_method text,
  expense_date date not null,
  created_at timestamp with time zone default timezone('utc'::text, now()) not null
);

-- Turn on RLS for expenses
alter table public.expenses enable row level security;

-- Expenses policies
create policy "Users can view their own expenses."
  on expenses for select
  using ( auth.uid() = user_id );

create policy "Users can insert their own expenses."
  on expenses for insert
  with check ( auth.uid() = user_id );

create policy "Users can update their own expenses."
  on expenses for update
  using ( auth.uid() = user_id );

create policy "Users can delete their own expenses."
  on expenses for delete
  using ( auth.uid() = user_id );

-- Create a trigger to automatically create a profile entry when a new user signs up
-- function to handle new user
create or replace function public.handle_new_user()
returns trigger as $$
begin
  insert into public.profiles (id, full_name)
  values (new.id, new.raw_user_meta_data->>'full_name');
  return new;
end;
$$ language plpgsql security definer;

-- trigger
create trigger on_auth_user_created
  after insert on auth.users
  for each row execute procedure public.handle_new_user();
