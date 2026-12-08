-- Dán toàn bộ nội dung file này vào Supabase > SQL Editor > New query > Run (chỉ chạy một lần).
-- Bảng chỉ chứa dữ liệu ĐÃ MÃ HÓA từ trình duyệt; mỗi người chỉ đọc/ghi được hàng của chính mình (RLS).

create table if not exists public.vault (
  id         uuid primary key,
  user_id    uuid not null default auth.uid() references auth.users(id) on delete cascade,
  kind       text not null check (kind in ('keyinfo','settings','case','draft')),
  blob       text not null,
  updated_at timestamptz not null default now()
);

create index if not exists vault_user_kind on public.vault (user_id, kind);

-- tự cập nhật thời điểm sửa
create or replace function public.vault_touch() returns trigger language plpgsql as $$
begin new.updated_at := now(); return new; end $$;
drop trigger if exists vault_touch on public.vault;
create trigger vault_touch before update on public.vault for each row execute function public.vault_touch();

alter table public.vault enable row level security;

drop policy if exists "vault_select_own" on public.vault;
drop policy if exists "vault_insert_own" on public.vault;
drop policy if exists "vault_update_own" on public.vault;
drop policy if exists "vault_delete_own" on public.vault;

create policy "vault_select_own" on public.vault for select to authenticated using (user_id = auth.uid());
create policy "vault_insert_own" on public.vault for insert to authenticated with check (user_id = auth.uid());
create policy "vault_update_own" on public.vault for update to authenticated using (user_id = auth.uid()) with check (user_id = auth.uid());
create policy "vault_delete_own" on public.vault for delete to authenticated using (user_id = auth.uid());

-- người chưa đăng nhập (anon) không có quyền gì trên bảng này
revoke all on public.vault from anon;
grant select, insert, update, delete on public.vault to authenticated;
