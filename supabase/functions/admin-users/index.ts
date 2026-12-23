// admin-users · dipanggil dari aplikasi oleh akun Master atau Finance untuk kelola akun.
// Finance: tidak bisa membuat, mengubah, atau menghapus akun Master, dan tidak bisa menghapus akun permanen.
// Aksi: create {username,name,role,password,division?} · password {user_id,password} · active {user_id,active} · role {user_id,role}
import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2";

const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const json = (b: unknown, s = 200) =>
  new Response(JSON.stringify(b), { status: s, headers: { ...cors, "Content-Type": "application/json" } });
const DOMAIN = "upscale.local"; // username → email internal (tidak dipakai untuk kirim email)

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  const url = Deno.env.get("SUPABASE_URL")!;
  const anon = Deno.env.get("SUPABASE_ANON_KEY")!;
  const service = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
  const auth = req.headers.get("Authorization") ?? "";
  // 1. siapa pemanggilnya?
  const caller = createClient(url, anon, { global: { headers: { Authorization: auth } } });
  const { data: me } = await caller.auth.getUser();
  if (!me?.user) return json({ error: "Belum masuk" }, 401);
  const { data: prof } = await caller.from("profiles").select("role,active").eq("id", me.user.id).single();
  if (!prof || !prof.active || !["master", "finance"].includes(prof.role)) return json({ error: "Hanya Master & Finance yang bisa mengelola akun" }, 403);
  const isMaster = prof.role === "master";
  // 2. jalankan aksi dengan service role
  const admin = createClient(url, service);
  const body = await req.json().catch(() => ({}));
  const a = body.action;
  const ROLES = isMaster ? ["master", "finance", "accounting", "staff"] : ["finance", "accounting", "staff"];
  try {
    if (!isMaster) {
      // hak Finance bisa dicabut Master lewat Hak Akses Peran
      const { data: ps, error: pe } = await admin.from("settings").select("data").eq("key", "perms").maybeSingle();
      if (pe) return json({ error: pe.message }, 400);
      if (ps?.data?.Finance?.users === false) return json({ error: "Hak mengelola akun dicabut oleh Master" }, 403);
      if (a === "delete") return json({ error: "Hanya Master yang bisa menghapus akun. Nonaktifkan saja akunnya." }, 403);
      if (a !== "create") {
        const { data: tgt } = await admin.from("profiles").select("role").eq("id", body.user_id).single();
        if (!tgt) return json({ error: "Akun tidak ditemukan" }, 404);
        if (tgt.role === "master") return json({ error: "Akun Master hanya bisa diubah oleh Master" }, 403);
      }
    }
    if (a === "create") {
      const username = String(body.username || "").trim().toLowerCase();
      if (!/^[a-z0-9._-]{3,}$/.test(username)) return json({ error: "Nama pengguna minimal 3 huruf kecil/angka" }, 400);
      if (!body.password || String(body.password).length < 6) return json({ error: "Kata sandi minimal 6 karakter" }, 400);
      if (!ROLES.includes(body.role)) return json({ error: body.role === "master" ? "Hanya Master yang bisa membuat akun Master" : "Peran tidak valid" }, 400);
      const role = body.role;
      const { data, error } = await admin.auth.admin.createUser({
        email: `${username}@${DOMAIN}`, password: body.password, email_confirm: true,
        user_metadata: { username, name: body.name || username },
      });
      if (error) return json({ error: error.message }, 400);
      // pemicu database membuat profil nonaktif; peran sebenarnya hanya ditulis dari sini
      const { data: made, error: e2 } = await admin.from("profiles").upsert({
        id: data.user.id, username, name: body.name || username, role, active: true, division: body.division || null,
      }).select("id");
      if (e2 || !made?.length) {
        await admin.auth.admin.deleteUser(data.user.id);
        return json({ error: e2?.message || "Profil gagal dibuat" }, 400);
      }
      return json({ ok: true, user_id: data.user.id });
    }
    if (a === "password") {
      if (!body.password || String(body.password).length < 6) return json({ error: "Kata sandi minimal 6 karakter" }, 400);
      const { error } = await admin.auth.admin.updateUserById(body.user_id, { password: body.password });
      if (error) return json({ error: error.message }, 400);
      return json({ ok: true });
    }
    if (a === "active") {
      if (body.user_id === me.user.id) return json({ error: "Tidak bisa menonaktifkan akun sendiri" }, 400);
      const { error } = await admin.from("profiles").update({ active: !!body.active }).eq("id", body.user_id);
      if (error) return json({ error: error.message }, 400);
      if (!body.active) await admin.auth.admin.signOut?.(body.user_id).catch(() => {});
      return json({ ok: true });
    }
    if (a === "role") {
      const role = ROLES.includes(body.role) ? body.role : null;
      if (!role) return json({ error: body.role === "master" ? "Hanya Master yang bisa memberi peran Master" : "Peran tidak valid" }, 400);
      if (body.user_id === me.user.id) return json({ error: "Tidak bisa mengubah peran sendiri" }, 400);
      const { error } = await admin.from("profiles").update({ role }).eq("id", body.user_id);
      if (error) return json({ error: error.message }, 400);
      return json({ ok: true });
    }
    if (a === "delete") {
      if (body.user_id === me.user.id) return json({ error: "Tidak bisa menghapus akun sendiri" }, 400);
      const { error } = await admin.auth.admin.deleteUser(body.user_id);
      if (error) return json({ error: error.message }, 400);
      return json({ ok: true });
    }
    return json({ error: "Aksi tidak dikenal" }, 400);
  } catch (e) {
    return json({ error: String(e) }, 500);
  }
});
