import { createFileRoute } from "@tanstack/react-router";
import { useQuery } from "@tanstack/react-query";
import { AppLayout, Card, PageHeader, Badge, EmptyState } from "@/components/AppLayout";
import { api } from "@/lib/api";
import { priorityTone, relativeTime, slaRemaining, statusTone, initials } from "@/lib/format";
import {
  ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, PieChart, Pie, Cell, Legend,
} from "recharts";
import { AlertTriangle, ArrowUpRight, CheckCircle2, Clock, Inbox, TrendingUp, Users, ShieldAlert, Sparkles, Brain, CheckSquare } from "lucide-react";
import { Link } from "@tanstack/react-router";

export const Route = createFileRoute("/dashboard")({
  head: () => ({ meta: [{ title: "Dashboard — SupportFlow AI" }] }),
  component: Dashboard,
});

function Dashboard() {
  const tickets = useQuery({ queryKey: ["tickets"], queryFn: api.listTickets });
  const users = useQuery({ queryKey: ["users"], queryFn: api.listUsers });
  const categories = useQuery({ queryKey: ["categories"], queryFn: api.listCategories });
  const dashboard = useQuery({ queryKey: ["dashboard-summary"], queryFn: api.getDashboardSummary });

  const data = tickets.data ?? [];
  const open = data.filter((t) => !["RESOLVED", "CLOSED"].includes(t.status));
  const overdue = open.filter((t) => new Date(t.slaDueAt).getTime() < Date.now());
  const escalations = data.filter((t) => t.status === "ESCALATED").slice(0, 5);

  const byCategory = (categories.data ?? []).map((c) => ({
    name: c.name,
    tickets: data.filter((t) => t.categoryId === c.id).length,
  }));
  const byPriority = (["LOW", "MEDIUM", "HIGH", "CRITICAL"] as const).map((p, i) => ({
    name: p,
    value: data.filter((t) => t.priority === p).length,
    color: ["oklch(0.70 0.02 250)", "oklch(0.62 0.14 240)", "oklch(0.75 0.15 75)", "oklch(0.58 0.22 27)"][i],
  }));
  const agents = (users.data ?? []).filter((u) => u.role === "AGENT").map((a) => ({
    agent: a, count: data.filter((t) => t.assignedAgentId === a.id && !["RESOLVED", "CLOSED"].includes(t.status)).length,
  }));

  const slaCompliance = data.length
    ? Math.round((1 - overdue.length / Math.max(open.length, 1)) * 1000) / 10
    : 100;

  return (
    <AppLayout>
      <PageHeader
        title="Support operations dashboard"
        description="Live view of open work, SLA posture, and team load across all queues."
      />
      <div className="px-4 md:px-6 pb-8 space-y-6">
        {/* KPI row */}
        <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
          <Kpi label="Open tickets" value={open.length} icon={Inbox} trend="+12 today" />
          <Kpi label="Overdue" value={overdue.length} icon={AlertTriangle} trend={`${overdue.length} need attention`} tone="destructive" />
          <Kpi label="Avg first response" value="14m" icon={Clock} trend="-2m vs last week" tone="success" />
          <Kpi label="Avg resolution" value="3h 42m" icon={CheckCircle2} trend="-18m vs last week" tone="success" />
          <Kpi label="SLA compliance" value={`${slaCompliance}%`} icon={TrendingUp} trend="Rolling 7 days" />
        </div>

        {/* Intelligence Posture KPIs */}
        <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
          <Kpi label="Potential duplicates" value={dashboard.data?.potentialDuplicatesCount ?? 0} icon={AlertTriangle} trend="Identified last 30d" tone={dashboard.data?.potentialDuplicatesCount ? "destructive" : undefined} />
          <Kpi label="Tickets at risk" value={dashboard.data?.ticketsAtRiskCount ?? 0} icon={ShieldAlert} trend="Nearing SLA breach" tone={dashboard.data?.ticketsAtRiskCount ? "destructive" : undefined} />
          <Kpi label="Duplicate rate" value={`${dashboard.data?.duplicateRatePercentage ?? 0}%`} icon={TrendingUp} trend="Of total volume" />
          <Kpi label="Avg queue age" value={`${dashboard.data?.averageQueueAgeHours ?? 0}h`} icon={Clock} trend="Across all departments" />
          <Kpi label="SOP suggestions used" value={dashboard.data?.knowledgeSuggestionsUsedCount ?? 0} icon={Sparkles} trend="Total KB views triggered" tone="success" />
        </div>

        {/* Charts */}
        <div className="grid lg:grid-cols-3 gap-4">
          <Card className="lg:col-span-2 p-5">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h3 className="text-sm font-semibold">Ticket volume by category</h3>
                <p className="text-xs text-muted-foreground">Across all queues, last 30 days</p>
              </div>
            </div>
            <div className="h-72">
              <ResponsiveContainer>
                <BarChart data={byCategory}>
                  <CartesianGrid strokeDasharray="3 3" stroke="oklch(0.92 0.01 250)" vertical={false} />
                  <XAxis dataKey="name" stroke="oklch(0.50 0.02 250)" fontSize={11} tickLine={false} axisLine={false} />
                  <YAxis stroke="oklch(0.50 0.02 250)" fontSize={11} tickLine={false} axisLine={false} />
                  <Tooltip cursor={{ fill: "oklch(0.96 0.008 250)" }} contentStyle={{ borderRadius: 8, border: "1px solid oklch(0.92 0.01 250)", fontSize: 12 }} />
                  <Bar dataKey="tickets" fill="oklch(0.55 0.13 220)" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </Card>
          <Card className="p-5">
            <h3 className="text-sm font-semibold mb-1">Tickets by priority</h3>
            <p className="text-xs text-muted-foreground mb-4">Open ticket distribution</p>
            <div className="h-72">
              <ResponsiveContainer>
                <PieChart>
                  <Pie data={byPriority} dataKey="value" nameKey="name" innerRadius={50} outerRadius={85} paddingAngle={2}>
                    {byPriority.map((p) => <Cell key={p.name} fill={p.color} />)}
                  </Pie>
                  <Legend wrapperStyle={{ fontSize: 11 }} />
                  <Tooltip contentStyle={{ borderRadius: 8, border: "1px solid oklch(0.92 0.01 250)", fontSize: 12 }} />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </Card>
        </div>

        {/* Agent workload + escalations */}
        <div className="grid lg:grid-cols-3 gap-4">
          <Card className="lg:col-span-2">
            <div className="flex items-center justify-between p-5 pb-3">
              <div>
                <h3 className="text-sm font-semibold flex items-center gap-2"><Users className="size-4" /> Agent workload</h3>
                <p className="text-xs text-muted-foreground">Active assignments per agent</p>
              </div>
            </div>
            <div className="px-5 pb-5 space-y-3">
              {agents.length === 0 && <EmptyState icon={Users} title="No agents yet" description="Invite agents to begin distributing work." />}
              {agents.map(({ agent, count }) => {
                const pct = Math.min(100, count * 12);
                return (
                  <div key={agent.id} className="flex items-center gap-3">
                    <div className="size-8 rounded-full grid place-items-center text-xs font-semibold text-white" style={{ background: agent.avatarColor }}>
                      {initials(agent.name)}
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="flex justify-between text-sm">
                        <span className="font-medium truncate">{agent.name}</span>
                        <span className="text-muted-foreground">{count} active</span>
                      </div>
                      <div className="mt-1.5 h-1.5 rounded-full bg-secondary overflow-hidden">
                        <div className="h-full bg-primary rounded-full transition-all" style={{ width: `${pct}%` }} />
                      </div>
                      <div className="text-[11px] text-muted-foreground mt-0.5">{agent.team}</div>
                    </div>
                  </div>
                );
              })}
            </div>
          </Card>

          <Card>
            <div className="p-5 pb-3 flex items-center justify-between">
              <div>
                <h3 className="text-sm font-semibold flex items-center gap-2"><AlertTriangle className="size-4 text-destructive" /> Recent escalations</h3>
                <p className="text-xs text-muted-foreground">Needs manager attention</p>
              </div>
              <Link to="/tickets" className="text-xs text-primary inline-flex items-center gap-0.5 hover:underline">
                View all <ArrowUpRight className="size-3" />
              </Link>
            </div>
            <div className="px-2 pb-3">
              {escalations.length === 0 && <div className="px-4 py-6 text-xs text-muted-foreground text-center">No active escalations 🎉</div>}
              {escalations.map((t) => {
                const sla = slaRemaining(t.slaDueAt);
                return (
                  <Link key={t.id} to="/tickets/$id" params={{ id: t.id }} className="block px-3 py-2 rounded-md hover:bg-secondary">
                    <div className="flex items-center gap-2">
                      <span className="font-mono text-[11px] text-muted-foreground">{t.key}</span>
                      <Badge className={priorityTone[t.priority]}>{t.priority}</Badge>
                    </div>
                    <div className="text-sm font-medium mt-0.5 line-clamp-1">{t.title}</div>
                    <div className="text-[11px] text-muted-foreground mt-0.5">
                      Updated {relativeTime(t.updatedAt)} · <span className={sla.overdue ? "text-destructive" : ""}>SLA {sla.label}</span>
                    </div>
                  </Link>
                );
              })}
            </div>
          </Card>
        </div>

        {/* Queue Health & Workload Lists */}
        <div className="grid lg:grid-cols-3 gap-4">
          {/* Queue Health Card */}
          <Card className="lg:col-span-2 p-5 space-y-4">
            <div>
              <h3 className="text-sm font-semibold">Queue Health & Operational Load</h3>
              <p className="text-xs text-muted-foreground">Dynamic department resource and congestion index</p>
            </div>
            <div className="space-y-3">
              {dashboard.data?.queueHealth?.map((qh: any) => (
                <div key={qh.queueId} className="flex items-center justify-between p-3 rounded-lg border border-border bg-card/50 text-xs">
                  <div className="space-y-0.5">
                    <div className="font-semibold text-foreground">{qh.queueName}</div>
                    <div className="text-[10px] text-muted-foreground">{qh.openTicketsCount} active tickets</div>
                  </div>
                  <div className="flex items-center gap-3">
                    <Badge className={
                      qh.status === "Healthy" ? "bg-emerald-500/10 text-emerald-500 border-emerald-500/20" :
                      qh.status === "Warning" ? "bg-amber-500/10 text-amber-500 border-amber-500/20" :
                      "bg-rose-500/10 text-rose-500 border-rose-500/20"
                    }>
                      {qh.status}
                    </Badge>
                    <span className="font-mono font-semibold text-sm">{qh.healthScore}%</span>
                  </div>
                </div>
              ))}
            </div>
          </Card>

          {/* Top Resolvers */}
          <Card className="p-5 space-y-4">
            <div>
              <h3 className="text-sm font-semibold">Top Resolving Agents</h3>
              <p className="text-xs text-muted-foreground">Highest resolutions in the system</p>
            </div>
            <div className="space-y-3">
              {dashboard.data?.topAgents?.map((ta: any, idx: number) => (
                <div key={idx} className="flex items-center justify-between text-xs border-b border-border/40 pb-2 last:border-0 last:pb-0">
                  <span className="font-medium">{ta.agentName}</span>
                  <Badge variant="outline" className="font-mono text-[10px] font-semibold text-emerald-500 bg-emerald-500/5 border-emerald-500/10">
                    {ta.resolvedCount} Resolved
                  </Badge>
                </div>
              ))}
            </div>
          </Card>
        </div>

        {/* Recent tickets list */}
        <Card>
          <div className="flex items-center justify-between p-5 pb-3">
            <h3 className="text-sm font-semibold">Latest activity</h3>
            <Link to="/tickets" className="text-xs text-primary inline-flex items-center gap-0.5 hover:underline">
              Open inbox <ArrowUpRight className="size-3" />
            </Link>
          </div>
          <div className="divide-y divide-border">
            {data.slice(0, 8).map((t) => {
              const sla = slaRemaining(t.slaDueAt);
              return (
                <Link key={t.id} to="/tickets/$id" params={{ id: t.id }} className="flex items-center gap-3 px-5 py-3 hover:bg-secondary/50">
                  <span className="font-mono text-[11px] text-muted-foreground w-16">{t.key}</span>
                  <Badge className={statusTone[t.status]}>{t.status.replace("_", " ")}</Badge>
                  <Badge className={priorityTone[t.priority]}>{t.priority}</Badge>
                  <span className="flex-1 text-sm truncate">{t.title}</span>
                  <span className={`text-xs ${sla.overdue ? "text-destructive" : "text-muted-foreground"}`}>{sla.label}</span>
                </Link>
              );
            })}
          </div>
        </Card>
      </div>
    </AppLayout>
  );
}

function Kpi({ label, value, icon: Icon, trend, tone }: {
  label: string; value: string | number; icon: typeof Inbox; trend?: string; tone?: "destructive" | "success";
}) {
  const toneClass = tone === "destructive" ? "text-destructive" : tone === "success" ? "text-success" : "text-muted-foreground";
  return (
    <Card className="p-4">
      <div className="flex items-center justify-between">
        <div className="text-xs text-muted-foreground">{label}</div>
        <Icon className="size-4 text-muted-foreground" />
      </div>
      <div className="mt-2 text-2xl font-semibold tracking-tight">{value}</div>
      {trend && <div className={`mt-1 text-[11px] ${toneClass}`}>{trend}</div>}
    </Card>
  );
}
