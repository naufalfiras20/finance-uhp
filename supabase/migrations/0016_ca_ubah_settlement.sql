-- Settlement CA bisa dibuka lagi dan diubah pengaju selama belum Selesai.
-- Fungsi lengkap (lanjutan 0015). Yang baru ditandai [0016].
create or replace function public._budget_touch() returns trigger language plpgsql set search_path = public as $$
declare r app_role := public.app_role(); fin boolean := r in ('master','finance'); u text := auth.uid()::text;
  os text; ns text; cfg jsonb; ch jsonb; i int; n int; pr jsonb; its jsonb; fls jsonb; dif numeric;
begin
  new.status := new.data->>'status';
  new.by_user := nullif(new.data->>'by','')::uuid;
  new.appr1 := nullif(new.data->>'appr1','')::uuid;
  new.updated_at := now();
  new.updated_by := auth.uid();
  -- [0014] CA hanya bisa Selesai bila semua nota oke, tidak ada top up yang diproses, dan selisihnya sudah dibayar/diterima. Berlaku juga untuk Finance.
  if auth.uid() is not null and tg_op = 'UPDATE' and new.status = 'done' and old.status is distinct from 'done'
     and new.data->>'kind' = 'CA' and coalesce(new.data->>'topOf','') = '' then
    its := case when jsonb_typeof(new.data->'settle'->'items') = 'array' then new.data->'settle'->'items' else '[]'::jsonb end;
    fls := case when jsonb_typeof(new.data->'settle'->'files') = 'array' then new.data->'settle'->'files' else '[]'::jsonb end;
    if jsonb_array_length(its) = 0 and new.data->>'run' is distinct from 'true' then raise exception 'CA belum bisa selesai: settlement belum diisi'; end if;
    if exists (select 1 from jsonb_array_elements(fls) f where f->'chk'->>'s' is distinct from 'ok')
       or exists (select 1 from jsonb_array_elements(its) x where coalesce(x->'nota'->>'u', x->'nota'->>'p', '') <> '' and x->'chk'->>'s' is distinct from 'ok')
       or (jsonb_array_length(fls) = 0 and exists (select 1 from jsonb_array_elements(its) x where coalesce(x->'nota'->>'u', x->'nota'->>'p', '') = '' and coalesce(nullif(x->>'amt','')::numeric, 0) <> 0)) then
      raise exception 'CA belum bisa selesai: masih ada nota yang kosong, belum dicek, atau perlu revisi';
    end if;
    if exists (select 1 from public.budget_requests k where k.data->>'topOf' = new.id and k.status in ('appr1','fin','approved')) then
      raise exception 'CA belum bisa selesai: masih ada top up yang diproses';
    end if;
    dif := round(coalesce((select sum(coalesce(nullif(x->>'amt','')::numeric, 0)) from jsonb_array_elements(its) x), 0)
      - coalesce(nullif(new.data->>'amount','')::numeric, 0)
      - coalesce((select sum(coalesce(nullif(k.data->>'amount','')::numeric, 0)) from public.budget_requests k
          where new.data->>'run' = 'true' and k.data->>'topOf' = new.id and k.status = 'done' and k.data->'pay' is not null), 0));
    if dif <> 0 and (coalesce(nullif(new.data->'diff'->>'amt','')::numeric, 0) <> dif or coalesce(new.data->'diff'->>'date','') = ''
        or jsonb_typeof(new.data->'diff'->'files') is distinct from 'array' or new.data->'diff'->'files' = '[]'::jsonb) then
      raise exception 'CA belum bisa selesai: % belum dicatat beserta buktinya', case when dif > 0 then 'reimburse' else 'pengembalian dana' end;
    end if;
  end if;
  -- [0016] settlement yang sedang dibuka lagi oleh pengaju tidak bisa disetujui dari layar lama
  if auth.uid() is not null and tg_op = 'UPDATE' and old.status = 'ca_open' and new.status in ('st_diff','done') and new.data->>'kind' = 'CA' then
    raise exception 'Settlement ini sedang diubah pengaju dan belum diajukan lagi';
  end if;
  if fin or auth.uid() is null then return new; end if;
  if r = 'accounting' then raise exception 'Accounting hanya bisa melihat'; end if;
  if exists (
      select 1 from jsonb_array_elements(case when jsonb_typeof(new.data->'settle'->'files') = 'array' then new.data->'settle'->'files' else '[]'::jsonb end) nf
      where nf->'chk'->>'s' = 'ok' and not exists (
        select 1 from jsonb_array_elements(case when tg_op = 'UPDATE' and jsonb_typeof(old.data->'settle'->'files') = 'array' then old.data->'settle'->'files' else '[]'::jsonb end) ofl
        where ofl = nf)) then
    raise exception 'Hanya Finance yang bisa menandai bukti sudah oke';
  end if;
  -- [0013] rincian yang notanya sudah oke: hanya Finance yang menandai. [0016] pengaju boleh mengubahnya, tetapi tanda Oke-nya hilang dan dicek ulang
  if exists (
      select 1 from jsonb_array_elements(case when jsonb_typeof(new.data->'settle'->'items') = 'array' then new.data->'settle'->'items' else '[]'::jsonb end) nf
      where nf->'chk'->>'s' = 'ok' and not exists (
        select 1 from jsonb_array_elements(case when tg_op = 'UPDATE' and jsonb_typeof(old.data->'settle'->'items') = 'array' then old.data->'settle'->'items' else '[]'::jsonb end) o
        where o = nf)) then
    raise exception 'Hanya Finance yang bisa menandai nota sudah oke';
  end if;
  ns := new.status;
  os := case when tg_op = 'INSERT' then 'draft' else old.status end;
  -- [0013] jenis CA, induk, dan tanggal selesai program terkunci setelah diajukan
  if tg_op = 'UPDATE' and old.status not in ('draft','rejected') and (
      (old.data->'run') is distinct from (new.data->'run') or (old.data->'runEnd') is distinct from (new.data->'runEnd')
      or (old.data->'topOf') is distinct from (new.data->'topOf')) then
    raise exception 'Jenis CA dan tanggal selesai program tidak bisa diubah setelah diajukan';
  end if;
  if new.data->>'by' = u and (tg_op = 'INSERT' or old.by_user::text = u) then
    if tg_op = 'UPDATE' and old.data->>'invDefer' = 'true' and ns = os
       and (old.data - 'files' - 'invDefer' - 'invDoneAt' - 'hist') = (new.data - 'files' - 'invDefer' - 'invDoneAt' - 'hist') then
      return new;
    end if;
    if tg_op = 'UPDATE' and old.status not in ('draft','rejected') and (
      (old.data->'items') is distinct from (new.data->'items') or (old.data->'amount') is distinct from (new.data->'amount')
      or (old.data->'pay') is distinct from (new.data->'pay') or (old.data->'chain') is distinct from (new.data->'chain')) then
      raise exception 'Isi pengajuan tidak bisa diubah setelah diajukan';
    end if;
    if os in ('draft','rejected') and ns in ('draft','cancelled') then return new; end if;
    if os in ('draft','rejected') and ns in ('appr1','fin') then
      -- [0013] top up: induknya CA Berjalan milik sendiri yang masih terbuka dan semua pemakaiannya sudah bernota
      if coalesce(new.data->>'topOf','') <> '' then
        select b.data into pr from public.budget_requests b where b.id = new.data->>'topOf' and b.by_user = auth.uid();
        if pr is null or pr->>'run' is distinct from 'true' or pr->>'status' is distinct from 'ca_open' then
          raise exception 'Top up hanya untuk CA Berjalan Anda yang masih terbuka';
        end if;
        if (pr->>'runEnd')::date < (now() at time zone 'Asia/Jakarta')::date then raise exception 'Tanggal selesai program sudah lewat'; end if;
        if (pr->'payee') is distinct from (new.data->'payee') then raise exception 'Penerima top up harus sama dengan CA-nya'; end if;
        if exists (select 1 from jsonb_array_elements(case when jsonb_typeof(pr->'settle'->'items') = 'array' then pr->'settle'->'items' else '[]'::jsonb end) x
            where coalesce(x->'nota'->>'u', x->'nota'->>'p', '') = '' or x->'chk'->>'s' = 'rev') then
          raise exception 'Semua pemakaian harus ada notanya dan tidak ada yang menunggu revisi sebelum top up';
        end if;
      end if;
      select s.data -> u into cfg from public.settings s where s.key = 'people';
      if cfg is null or jsonb_typeof(cfg->'chain') is distinct from 'array' then raise exception 'Jenjang approval Anda belum diatur'; end if;
      ch := cfg->'chain';
      if (new.data->'chain') is distinct from ch then raise exception 'Jenjang approval tidak sesuai pengaturan'; end if;
      if jsonb_array_length(ch) = 0 then
        if ns <> 'fin' then raise exception 'Harus langsung ke Finance'; end if;
      elsif ns <> 'appr1' or (new.data->>'appr1') is distinct from (ch->>0) then raise exception 'Harus lewat approver pertama'; end if;
      return new;
    end if;
    if os in ('appr1','fin') and ns = 'cancelled' then return new; end if;
    if os = 'ca_open' and ns = 'ca_open' then return new; end if;
    -- [0016] pengaju boleh membuka lagi settlement selama belum selesai; isinya baru bisa diubah setelah terbuka
    if os in ('st_appr1','st_fin','st_diff') and ns = 'ca_open' then
      if coalesce(jsonb_typeof(old.data->'ret'),'null') = 'null' and coalesce(jsonb_typeof(old.data->'diff'),'null') = 'null'
         and (old.data - array['status','appr1','rejectNote','retTo','retNote','hist','rev']) = (new.data - array['status','appr1','rejectNote','retTo','retNote','hist','rev']) then return new; end if;
      raise exception 'Settlement ini tidak bisa dibuka lagi: pengembalian atau reimburse-nya sudah diproses';
    end if;
    -- [0014] pengaju hanya boleh mengirim bukti pengembalian dana, dan tidak bisa mengubahnya setelah terkirim
    if os = 'st_diff' and ns = 'st_diff' then
      if coalesce(jsonb_typeof(old.data->'ret'),'null') = 'null' and jsonb_typeof(new.data->'ret'->'files') = 'array' and new.data->'ret'->'files' <> '[]'::jsonb
         and (old.data - 'ret' - 'hist' - 'rev') = (new.data - 'ret' - 'hist' - 'rev') then return new; end if;
      raise exception 'Hanya bukti pengembalian dana yang bisa dikirim pada tahap ini';
    end if;
    if os = 'ca_open' and ns in ('st_appr1','st_fin') then
      ch := coalesce(old.data->'chain','[]'::jsonb);
      if jsonb_array_length(ch) = 0 then
        if ns <> 'st_fin' then raise exception 'Settlement langsung ke Finance'; end if;
      elsif ns <> 'st_appr1' or (new.data->>'appr1') is distinct from (ch->>0) then raise exception 'Settlement harus lewat approver pertama'; end if;
      -- [0015] pemakaian melebihi dana CA: rekening reimburse dan alasannya wajib
      dif := round(coalesce((select sum(coalesce(nullif(x->>'amt','')::numeric, 0)) from jsonb_array_elements(case when jsonb_typeof(new.data->'settle'->'items') = 'array' then new.data->'settle'->'items' else '[]'::jsonb end) x), 0)
        - coalesce(nullif(new.data->>'amount','')::numeric, 0)
        - coalesce((select sum(coalesce(nullif(k.data->>'amount','')::numeric, 0)) from public.budget_requests k
            where new.data->>'run' = 'true' and k.data->>'topOf' = new.id and k.status = 'done' and k.data->'pay' is not null), 0));
      pr := new.data->'settle'->'reim';
      if dif > 0 and (coalesce(trim(pr->>'bank'),'') = '' or coalesce(trim(pr->>'acc'),'') = '' or coalesce(trim(pr->>'accName'),'') = '' or coalesce(trim(pr->>'why'),'') = '') then
        raise exception 'Pemakaian melebihi dana CA: isi rekening reimburse dan alasannya';
      end if;
      return new;
    end if;
  end if;
  if tg_op = 'UPDATE' and old.appr1::text = u and old.status in ('appr1','st_appr1') then
    if (old.data->'items') is distinct from (new.data->'items') or (old.data->'amount') is distinct from (new.data->'amount')
      or (old.data->'chain') is distinct from (new.data->'chain') or (old.data->'pay') is distinct from (new.data->'pay')
      or (old.data->'settle'->'items') is distinct from (new.data->'settle'->'items') or (old.data->'settle'->'reim') is distinct from (new.data->'settle'->'reim') or new.by_user is distinct from old.by_user then
      raise exception 'Approver hanya bisa menyetujui atau menolak';
    end if;
    if old.status = 'appr1' and ns = 'rejected' then return new; end if;
    if old.status = 'st_appr1' and ns = 'ca_open' then return new; end if;
    ch := coalesce(old.data->'chain','[]'::jsonb); n := jsonb_array_length(ch);
    select t.ord - 1 into i from jsonb_array_elements_text(ch) with ordinality as t(v, ord) where t.v = u limit 1;
    if i is not null and i < n - 1 then
      if ns = old.status and (new.data->>'appr1') = (ch->>(i + 1)) then return new; end if;
    elsif (old.status = 'appr1' and ns = 'fin') or (old.status = 'st_appr1' and ns = 'st_fin') then
      return new;
    end if;
    raise exception 'Langkah approval tidak valid';
  end if;
  raise exception 'Tidak berwenang mengubah pengajuan ini (status %)', os;
end $$;
