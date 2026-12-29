import { createClient } from "@supabase/supabase-js";

const url = process.env.NEXT_PUBLIC_SUPABASE_URL!;

// ruleid: supabase-secret-key-public-env
const b = createClient(url, process.env.NEXT_PUBLIC_SUPABASE_SECRET_KEY!);

// ruleid: supabase-secret-key-public-env
const c = createClient(url, process.env["NEXT_PUBLIC_SUPABASE_SECRET_KEY"]!);

// ruleid: supabase-secret-key-public-env
const d = createClient(url, import.meta.env.VITE_SUPABASE_SERVICE_KEY);

// ruleid: supabase-secret-key-public-env
const e = createClient(url, process.env.REACT_APP_SUPABASE_SERVICE_ROLE);

// ruleid: supabase-secret-key-public-env
const f = createClient(url, process.env.EXPO_PUBLIC_SUPABASE_SERVICE_ROLE_KEY!);

// ruleid: supabase-secret-key-public-env
const { NEXT_PUBLIC_SUPABASE_SECRET_KEY } = process.env;

// ruleid: supabase-secret-key-public-env
const { VITE_SUPABASE_SECRET_KEY: adminKey } = import.meta.env;

// ok: supabase-secret-key-public-env
const g = createClient(url, process.env.SUPABASE_SERVICE_ROLE_KEY!);

// ok: supabase-secret-key-public-env
const h = createClient(url, process.env.SUPABASE_SECRET_KEY!);

// ok: supabase-secret-key-public-env
const i = createClient(url, process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!);

// ok: supabase-secret-key-public-env
const j = createClient(url, process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY!);

// ok: supabase-secret-key-public-env
const k = import.meta.env.VITE_SUPABASE_ANON_KEY;

// ok: supabase-secret-key-public-env
const l = process.env.VITE_IAM_SERVICE_ROLE_ARN;

// ok: supabase-secret-key-public-env
const { NEXT_PUBLIC_SUPABASE_URL } = process.env;
