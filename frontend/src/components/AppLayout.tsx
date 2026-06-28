import { Link, useRouterState, useNavigate } from "@tanstack/react-router";
import { type ReactNode } from "react";
import {
  LayoutDashboard, Inbox, Layers, FolderTree, Timer, BookOpen,
  BarChart3, ShieldCheck, Users as UsersIcon, Settings as SettingsIcon,
  LogOut, Plus, Search, Bell,
} from "lucide-react";
import { useAuth } from "@/lib/auth";
import { initials } from "@/lib/format";
import type { Role } from "@/lib/api/types";

interface NavItem { to: string; label: string; icon: typeof Inbox; roles?: Role[] }

const nav: NavItem[] = [
  { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { to: "/tickets", label: "Tickets", icon: Inbox },
  { to: "/queues", label: "Queues", icon: Layers, roles: ["ADMIN", "SUPPORT_MANAGER", "AGENT"] },
  { to: "/categories", label: "Categories", icon: FolderTree, roles: ["ADMIN", "SUPPORT_MANAGER"] },
  { to: "/sla", label: "SLA Rules", icon: Timer, roles: ["ADMIN", "SUPPORT_MANAGER"] },
  { to: "/knowledge-base", label: "Knowledge Base", icon: BookOpen },
  { to: "/analytics", label: "Analytics", icon: BarChart3, roles: ["ADMIN", "SUPPORT_MANAGER"] },
  { to: "/audit", label: "Audit Log", icon: ShieldCheck, roles: ["ADMIN", "SUPPORT_MANAGER"] },
  { to: "/users", label: "Users", icon: UsersIcon, roles: ["ADMIN"] },
  { to: "/settings", label: "Settings", icon: SettingsIcon },
];

export function AppLayout({ children }: { children: ReactNode }) {
  const { user, signOut, setRole } = useAuth();
  const pathname = useRouterState({ select: (s) => s.location.pathname });
  const navigate = useNavigate();

  if (!user) {
    // Not authed → redirect to login (handled at route level too, but defensive)
    if (typeof window !== "undefined") navigate({ to: "/login" });
    return null;
  }

  const role = user.role;
  const visible = nav.filter((n) => !n.roles || n.roles.includes(role));

  return (
    <div className="flex min-h-screen bg-background text-foreground">
      {/* Sidebar */}
      <aside className="hidden md:flex w-64 shrink-0 flex-col bg-sidebar text-sidebar-foreground border-r border-sidebar-border">
        <div className="px-5 py-5 border-b border-sidebar-border">
          <Link to="/dashboard" className="flex items-center gap-2.5">
            <div className="size-8 rounded-md bg-sidebar-primary text-sidebar-primary-foreground grid place-items-center font-semibold">
              SF
            </div>
            <div className="leading-tight">
              <div className="text-sm font-semibold tracking-tight">SupportFlow AI</div>
              <div className="text-[11px] text-sidebar-foreground/60">Support Ops Platform</div>
            </div>
          </Link>
        </div>
        <nav className="flex-1 px-2 py-3 space-y-0.5 overflow-y-auto">
          {visible.map((item) => {
            const active = pathname === item.to || pathname.startsWith(item.to + "/");
            const Icon = item.icon;
            return (
              <Link
                key={item.to}
                to={item.to}
                className={`flex items-center gap-2.5 rounded-md px-3 py-2 text-sm transition-colors ${
                  active
                    ? "bg-sidebar-accent text-sidebar-accent-foreground"
                    : "text-sidebar-foreground/80 hover:bg-sidebar-accent/60 hover:text-sidebar-accent-foreground"
                }`}
              >
                <Icon className="size-4" />
                <span>{item.label}</span>
              </Link>
            );
          })}
        </nav>
        <div className="border-t border-sidebar-border p-3">
          <div className="flex items-center gap-2.5 px-2 py-1.5">
            <div
              className="size-8 rounded-full grid place-items-center text-xs font-semibold text-white"
              style={{ background: user.avatarColor }}
            >
              {initials(user.name)}
            </div>
            <div className="min-w-0 flex-1 leading-tight">
              <div className="text-sm font-medium truncate">{user.name}</div>
              <div className="text-[11px] text-sidebar-foreground/60 truncate">{role.replace("_", " ")}</div>
            </div>
            <button
              onClick={() => { signOut(); navigate({ to: "/login" }); }}
              className="p-1.5 rounded hover:bg-sidebar-accent text-sidebar-foreground/70 hover:text-sidebar-accent-foreground"
              title="Sign out"
            >
              <LogOut className="size-4" />
            </button>
          </div>
        </div>
      </aside>

      {/* Main */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="h-14 border-b border-border bg-card flex items-center gap-3 px-4 md:px-6">
          <div className="flex-1 max-w-md relative">
            <Search className="absolute left-2.5 top-1/2 -translate-y-1/2 size-4 text-muted-foreground" />
            <input
              placeholder="Search tickets, queues, KB…"
              className="w-full h-9 pl-8 pr-3 rounded-md bg-secondary text-sm border border-transparent focus:outline-none focus:border-ring focus:bg-background"
            />
          </div>
          <div className="flex items-center gap-2">
            <span className="h-9 px-2.5 flex items-center text-[10px] font-semibold tracking-wider uppercase rounded-md bg-secondary border border-border text-foreground">
              {role.replace("_", " ")}
            </span>
            <button className="h-9 px-2 rounded-md hover:bg-secondary text-muted-foreground" title="Notifications">
              <Bell className="size-4" />
            </button>
            <Link
              to="/tickets/new"
              className="h-9 inline-flex items-center gap-1.5 px-3 rounded-md bg-primary text-primary-foreground text-sm font-medium hover:opacity-90"
            >
              <Plus className="size-4" /> New ticket
            </Link>
          </div>
        </header>
        <main className="flex-1 min-w-0">{children}</main>
      </div>
    </div>
  );
}

export function PageHeader({
  title, description, actions,
}: { title: ReactNode; description?: ReactNode; actions?: ReactNode }) {
  return (
    <div className="flex flex-wrap items-end justify-between gap-3 px-4 md:px-6 pt-6 pb-4">
      <div className="min-w-0">
        <h1 className="text-2xl font-semibold tracking-tight">{title}</h1>
        {description && <div className="text-sm text-muted-foreground mt-1">{description}</div>}
      </div>
      {actions && <div className="flex items-center gap-2">{actions}</div>}
    </div>
  );
}

export function Card({ children, className = "" }: { children: ReactNode; className?: string }) {
  return (
    <div className={`bg-card border border-border rounded-lg ${className}`}>{children}</div>
  );
}

export function Badge({ children, className = "" }: { children: ReactNode; className?: string }) {
  return (
    <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-md border text-[11px] font-medium ${className}`}>
      {children}
    </span>
  );
}

export function EmptyState({ icon: Icon, title, description, action }: {
  icon: typeof Inbox; title: string; description: string; action?: ReactNode;
}) {
  return (
    <div className="flex flex-col items-center justify-center py-16 text-center px-6">
      <div className="size-12 rounded-full bg-secondary grid place-items-center text-muted-foreground mb-3">
        <Icon className="size-5" />
      </div>
      <div className="text-base font-medium">{title}</div>
      <p className="text-sm text-muted-foreground mt-1 max-w-sm">{description}</p>
      {action && <div className="mt-4">{action}</div>}
    </div>
  );
}

export function LoadingRows({ rows = 5 }: { rows?: number }) {
  return (
    <div className="divide-y divide-border">
      {Array.from({ length: rows }).map((_, i) => (
        <div key={i} className="px-4 py-3 flex gap-3 items-center">
          <div className="h-3 w-16 bg-secondary rounded animate-pulse" />
          <div className="h-3 flex-1 bg-secondary rounded animate-pulse" />
          <div className="h-3 w-20 bg-secondary rounded animate-pulse" />
        </div>
      ))}
    </div>
  );
}

export function ErrorState({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div className="m-6 p-4 rounded-md border border-destructive/30 bg-destructive/5 text-sm text-destructive flex items-center justify-between">
      <span>{message}</span>
      {onRetry && (
        <button onClick={onRetry} className="px-2 py-1 rounded bg-destructive text-destructive-foreground text-xs">
          Retry
        </button>
      )}
    </div>
  );
}
