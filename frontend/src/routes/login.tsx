import { createFileRoute, useNavigate, Navigate } from "@tanstack/react-router";
import { useState } from "react";
import { useAuth } from "@/lib/auth";
import { Workflow } from "lucide-react";

export const Route = createFileRoute("/login")({
  head: () => ({ meta: [{ title: "Sign in — SupportFlow AI" }] }),
  component: Login,
});

const demoAccounts = [
  { label: "Admin", email: "admin@supportflow.ai", password: "Admin@123" },
  { label: "Support Manager", email: "manager@supportflow.ai", password: "Manager@123" },
  { label: "Agent", email: "agent@supportflow.ai", password: "Agent@123" },
  { label: "Requester", email: "requester@supportflow.ai", password: "Requester@123" },
];

function Login() {
  const { user, signIn } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("admin@supportflow.ai");
  const [password, setPassword] = useState("Admin@123");
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  if (user) return <Navigate to="/dashboard" />;

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setErrorMsg(null);
    try {
      await signIn(email, password);
      navigate({ to: "/dashboard" });
    } catch (err: any) {
      setErrorMsg(err.message || "Invalid email or password");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen grid lg:grid-cols-2 bg-background">
      {/* Left brand panel */}
      <div className="hidden lg:flex flex-col justify-between p-12 bg-sidebar text-sidebar-foreground relative overflow-hidden">
        <div className="absolute inset-0 opacity-[0.08]"
          style={{ backgroundImage: "radial-gradient(circle at 20% 20%, var(--accent) 0, transparent 40%), radial-gradient(circle at 80% 70%, var(--accent) 0, transparent 50%)" }}
        />
        <div className="relative">
          <div className="flex items-center gap-2.5">
            <div className="size-10 rounded-lg bg-sidebar-primary text-sidebar-primary-foreground grid place-items-center">
              <Workflow className="size-5" />
            </div>
            <div>
              <div className="text-base font-semibold tracking-tight">SupportFlow AI</div>
              <div className="text-xs text-sidebar-foreground/60">Enterprise Support Operations</div>
            </div>
          </div>
        </div>
        <div className="relative space-y-6 max-w-md">
          <h2 className="text-3xl font-semibold tracking-tight leading-tight">
            Route every request to the right team, on time, every time.
          </h2>
          <p className="text-sm text-sidebar-foreground/70 leading-relaxed">
            Centralized ticket intake, queue management, and SLA intelligence for IT, HR shared services,
            logistics, and operations support — built for the enterprise.
          </p>
          <div className="grid grid-cols-3 gap-4 pt-4 border-t border-sidebar-border">
            <Stat label="SLA compliance" value="98.4%" />
            <Stat label="Avg. first response" value="11m" />
            <Stat label="Tickets/week" value="2.4k" />
          </div>
        </div>
        <div className="relative text-xs text-sidebar-foreground/50">© 2026 SupportFlow AI. Demo environment.</div>
      </div>

      {/* Right login form */}
      <div className="flex items-center justify-center p-6 lg:p-12">
        <div className="w-full max-w-sm">
          <div className="lg:hidden flex items-center gap-2 mb-8">
            <div className="size-9 rounded-md bg-primary text-primary-foreground grid place-items-center font-semibold">SF</div>
            <span className="font-semibold">SupportFlow AI</span>
          </div>
          <h1 className="text-2xl font-semibold tracking-tight">Sign in</h1>
          <p className="text-sm text-muted-foreground mt-1">Access your support operations workspace.</p>

          {errorMsg && (
            <div className="mt-4 p-3 rounded-md bg-destructive/10 border border-destructive/20 text-xs text-destructive">
              {errorMsg}
            </div>
          )}

          <form onSubmit={submit} className="mt-6 space-y-4">
            <Field label="Work email">
              <input
                type="email" required value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full h-10 px-3 rounded-md border border-input bg-background text-sm focus:outline-none focus:border-ring focus:ring-2 focus:ring-ring/20"
              />
            </Field>
            <Field label="Password">
              <input
                type="password" required value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full h-10 px-3 rounded-md border border-input bg-background text-sm focus:outline-none focus:border-ring focus:ring-2 focus:ring-ring/20"
              />
            </Field>
            <button
              type="submit" disabled={loading}
              className="w-full h-10 rounded-md bg-primary text-primary-foreground text-sm font-medium hover:opacity-90 disabled:opacity-60"
            >
              {loading ? "Signing in…" : "Continue"}
            </button>
          </form>

          <div className="mt-6">
            <div className="text-[11px] uppercase tracking-wider text-muted-foreground mb-2">Demo accounts</div>
            <div className="grid grid-cols-2 gap-2">
              {demoAccounts.map((a) => (
                <button
                  key={a.email}
                  onClick={() => { setEmail(a.email); setPassword(a.password); }}
                  className="text-left text-xs border border-border rounded-md px-2.5 py-2 hover:bg-secondary"
                >
                  <div className="font-medium">{a.label}</div>
                  <div className="text-muted-foreground truncate">{a.email}</div>
                </button>
              ))}
            </div>
          </div>
          <p className="text-[11px] text-muted-foreground mt-6">
            Passwords are validated. Use the demo accounts above for easy sign in.
          </p>
        </div>
      </div>
    </div>
  );
}

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <label className="block">
      <span className="text-xs font-medium text-foreground">{label}</span>
      <div className="mt-1.5">{children}</div>
    </label>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <div className="text-xl font-semibold">{value}</div>
      <div className="text-[11px] text-sidebar-foreground/60 mt-0.5">{label}</div>
    </div>
  );
}
