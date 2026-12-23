-- Akun baru hanya sah bila dibuat lewat fungsi admin-users (Master/Finance).
-- Pendaftaran langsung ke Auth tidak lagi dipercaya: peran dari metadata pendaftar diabaikan dan akunnya nonaktif.
create or replace function public.handle_new_user() returns trigger
language plpgsql security definer set search_path to 'public' as $function$
begin
  insert into public.profiles (id, username, name, role, active)
  values (new.id, new.email, new.email, 'staff', false)
  on conflict (id) do nothing;
  return new;
end $function$;

-- Akun nonaktif tidak bisa mengaktifkan dirinya sendiri; peran, divisi, dan status aktif tidak bisa diubah sendiri.
drop policy if exists "profiles self" on public.profiles;
create policy "profiles self" on public.profiles for update
  using (id = auth.uid() and public.app_role() is not null)
  with check (id = auth.uid() and active and role = public.app_role()
    and coalesce(division,'') = coalesce((select p.division from public.profiles p where p.id = auth.uid()),''));

drop policy if exists "profiles read" on public.profiles;
create policy "profiles read" on public.profiles for select
  using (id = auth.uid() or public.app_role() is not null);
