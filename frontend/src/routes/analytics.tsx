import { createFileRoute } from "@tanstack/react-router";
import { useQuery } from "@tanstack/react-query";
import { AppLayout, Card, PageHeader, Badge } from "@/components/AppLayout";
import { api } from "@/lib/api";
import {
  ResponsiveContainer, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, AreaChart, Area, BarChart, Bar, Legend, PieChart, Pie, Cell
} from "recharts";

export const Route = createFileRoute("/analytics")({
  head: () => ({ meta: [{ title: "Analytics — SupportFlow AI" }] }),
  component: AnalyticsPage,
});

const trend = Array.from({ length: 14 }).map((_, i) => ({
  day: `D${i + 1}`,
  created: 40 + Math.round(Math.sin(i / 2) * 12 + (i * 3) % 10),
  resolved: 35 + Math.round(Math.cos(i / 2) * 10 + (i * 5) % 12),
}));

const slaTrend = Array.from({ length: 12 }).map((_, i) => ({
  week: `W${i + 1}`,
  compliance: 90 + ((i * 7) % 9),
}));

function AnalyticsPage() {
  const queues = useQuery({ queryKey: ["queues"], queryFn: api.listQueues });
  const tickets = useQuery({ queryKey: ["tickets"], queryFn: api.listTickets });
  const queueHealth = useQuery({ queryKey: ["queue-health"], queryFn: api.getQueueHealth });
  const agentWorkload = useQuery({ queryKey: ["agent-workload"], queryFn: api.getAgentWorkload });

  const byQueue = (queues.data ?? []).map((q) => ({
    queue: q.name,
    open: (tickets.data ?? []).filter((t) => t.queueId === q.id && !["RESOLVED", "CLOSED"].includes(t.status)).length,
    resolved: (tickets.data ?? []).filter((t) => t.queueId === q.id && ["RESOLVED", "CLOSED"].includes(t.status)).length,
  }));

  // SLA Risk calculations
  const nowMs = Date.now();
  const openTickets = (tickets.data ?? []).filter((t) => !["RESOLVED", "CLOSED"].includes(t.status));
  const breachedCount = openTickets.filter((t) => new Date(t.slaDueAt).getTime() < nowMs).length;
  const atRiskCount = openTickets.filter((t) => {
    const diff = new Date(t.slaDueAt).getTime() - nowMs;
    return diff >= 0 && diff < 3600_000; // < 1 hr
  }).length;
  const warningCount = openTickets.filter((t) => {
    const diff = new Date(t.slaDueAt).getTime() - nowMs;
    return diff >= 3600_000 && diff < 4 * 3600_000; // < 4 hrs
  }).length;
  const healthyCount = Math.max(openTickets.length - breachedCount - atRiskCount - warningCount, 0);

  const riskDistribution = [
    { name: "Healthy", value: healthyCount, color: "oklch(0.62 0.15 155)" },
    { name: "Warning", value: warningCount, color: "oklch(0.75 0.15 75)" },
    { name: "At Risk", value: atRiskCount, color: "oklch(0.68 0.13 195)" },
    { name: "Breached", value: breachedCount, color: "oklch(0.58 0.22 27)" },
  ].filter(item => item.value > 0);

  const healthChartData = (queueHealth.data ?? []).map((qh) => ({
    name: qh.queueName,
    health: qh.healthScore
  }));

  const agentChartData = (agentWorkload.data ?? []).map((aw) => ({
    name: aw.agentName,
    openWork: aw.openWorkCount,
    criticalWork: aw.criticalCount
  }));

  return (
    <AppLayout>
      <PageHeader title="Analytics" description="Operational performance across queues and SLA targets." />
      <div className="px-4 md:px-6 pb-8 space-y-4">
        {/* Row 1 */}
        <div className="grid lg:grid-cols-2 gap-4">
          <Card className="p-5">
            <h3 className="text-sm font-semibold">Created vs Resolved (14d)</h3>
            <div className="h-64 mt-3">
              <ResponsiveContainer>
                <AreaChart data={trend}>
                  <defs>
                    <linearGradient id="g1" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="oklch(0.55 0.13 220)" stopOpacity={0.4} />
                      <stop offset="100%" stopColor="oklch(0.55 0.13 220)" stopOpacity={0} />
                    </linearGradient>
                    <linearGradient id="g2" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="oklch(0.62 0.15 155)" stopOpacity={0.4} />
                      <stop offset="100%" stopColor="oklch(0.62 0.15 155)" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="oklch(0.92 0.01 250)" vertical={false} />
                  <XAxis dataKey="day" stroke="oklch(0.50 0.02 250)" fontSize={11} tickLine={false} axisLine={false} />
                  <YAxis stroke="oklch(0.50 0.02 250)" fontSize={11} tickLine={false} axisLine={false} />
                  <Tooltip contentStyle={{ borderRadius: 8, border: "1px solid oklch(0.92 0.01 250)", fontSize: 12 }} />
                  <Legend wrapperStyle={{ fontSize: 11 }} />
                  <Area type="monotone" dataKey="created" stroke="oklch(0.55 0.13 220)" fill="url(#g1)" />
                  <Area type="monotone" dataKey="resolved" stroke="oklch(0.62 0.15 155)" fill="url(#g2)" />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </Card>

          <Card className="p-5">
            <h3 className="text-sm font-semibold">SLA compliance (rolling)</h3>
            <div className="h-64 mt-3">
              <ResponsiveContainer>
                <LineChart data={slaTrend}>
                  <CartesianGrid strokeDasharray="3 3" stroke="oklch(0.92 0.01 250)" vertical={false} />
                  <XAxis dataKey="week" stroke="oklch(0.50 0.02 250)" fontSize={11} tickLine={false} axisLine={false} />
                  <YAxis domain={[80, 100]} stroke="oklch(0.50 0.02 250)" fontSize={11} tickLine={false} axisLine={false} />
                  <Tooltip contentStyle={{ borderRadius: 8, border: "1px solid oklch(0.92 0.01 250)", fontSize: 12 }} />
                  <Line type="monotone" dataKey="compliance" stroke="oklch(0.68 0.13 195)" strokeWidth={2} dot={{ r: 3 }} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </Card>
        </div>

        {/* Row 2 */}
        <div className="grid lg:grid-cols-3 gap-4">
          {/* SLA Risk Pie Chart */}
          <Card className="p-5 space-y-2">
            <h3 className="text-sm font-semibold">SLA Risk Distribution</h3>
            <div className="h-64 flex items-center justify-center">
              {riskDistribution.length === 0 ? (
                <div className="text-xs text-muted-foreground">No open tickets at risk</div>
              ) : (
                <ResponsiveContainer>
                  <PieChart>
                    <Pie
                      data={riskDistribution}
                      dataKey="value"
                      nameKey="name"
                      cx="50%"
                      cy="50%"
                      innerRadius={45}
                      outerRadius={75}
                      paddingAngle={3}
                    >
                      {riskDistribution.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip contentStyle={{ fontSize: 11 }} />
                    <Legend layout="horizontal" align="center" verticalAlign="bottom" wrapperStyle={{ fontSize: 10 }} />
                  </PieChart>
                </ResponsiveContainer>
              )}
            </div>
          </Card>

          {/* Queue Health Score */}
          <Card className="p-5 lg:col-span-2 space-y-2">
            <h3 className="text-sm font-semibold">Queue Health Performance Index</h3>
            <div className="h-64">
              <ResponsiveContainer>
                <BarChart data={healthChartData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="oklch(0.92 0.01 250)" vertical={false} />
                  <XAxis dataKey="name" stroke="oklch(0.50 0.02 250)" fontSize={10} tickLine={false} axisLine={false} />
                  <YAxis stroke="oklch(0.50 0.02 250)" fontSize={11} domain={[0, 100]} tickLine={false} axisLine={false} />
                  <Tooltip contentStyle={{ borderRadius: 8, fontSize: 11 }} />
                  <Bar dataKey="health" fill="oklch(0.68 0.13 195)" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </Card>
        </div>

        {/* Row 3 */}
        <div className="grid lg:grid-cols-2 gap-4">
          {/* Agent Load Bar Chart */}
          <Card className="p-5 space-y-2">
            <h3 className="text-sm font-semibold">Active Agent Workload & Hotspots</h3>
            <div className="h-64">
              <ResponsiveContainer>
                <BarChart data={agentChartData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="oklch(0.92 0.01 250)" vertical={false} />
                  <XAxis dataKey="name" stroke="oklch(0.50 0.02 250)" fontSize={11} tickLine={false} axisLine={false} />
                  <YAxis stroke="oklch(0.50 0.02 250)" fontSize={11} tickLine={false} axisLine={false} />
                  <Tooltip contentStyle={{ borderRadius: 8, fontSize: 11 }} />
                  <Legend wrapperStyle={{ fontSize: 11 }} />
                  <Bar dataKey="openWork" name="Open Tickets" fill="oklch(0.55 0.13 220)" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="criticalWork" name="Critical Tickets" fill="oklch(0.58 0.22 27)" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </Card>

          <Card className="p-5">
            <h3 className="text-sm font-semibold">Workload by queue</h3>
            <div className="h-64 mt-3">
              <ResponsiveContainer>
                <BarChart data={byQueue}>
                  <CartesianGrid strokeDasharray="3 3" stroke="oklch(0.92 0.01 250)" vertical={false} />
                  <XAxis dataKey="queue" stroke="oklch(0.50 0.02 250)" fontSize={11} tickLine={false} axisLine={false} />
                  <YAxis stroke="oklch(0.50 0.02 250)" fontSize={11} tickLine={false} axisLine={false} />
                  <Tooltip contentStyle={{ borderRadius: 8, border: "1px solid oklch(0.92 0.01 250)", fontSize: 12 }} />
                  <Legend wrapperStyle={{ fontSize: 11 }} />
                  <Bar dataKey="open" stackId="a" fill="oklch(0.55 0.13 220)" />
                  <Bar dataKey="resolved" stackId="a" fill="oklch(0.62 0.15 155)" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </Card>
        </div>
      </div>
    </AppLayout>
  );
}
