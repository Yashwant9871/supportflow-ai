import { createFileRoute, Link } from "@tanstack/react-router";
import { useQuery } from "@tanstack/react-query";
import { useMemo, useState } from "react";
import { AppLayout, Badge, Card, EmptyState, ErrorState, LoadingRows, PageHeader } from "@/components/AppLayout";
import { api } from "@/lib/api";
import { priorityTone, relativeTime, slaRemaining, statusTone } from "@/lib/format";
import type { Priority, TicketStatus } from "@/lib/api";
import { Filter, Inbox, Plus } from "lucide-react";

export const Route = createFileRoute("/tickets/")({
  head: () => ({ meta: [{ title: "Tickets — SupportFlow AI" }] }),
  component: TicketsPage,
});

const statuses: TicketStatus[] = ["NEW", "TRIAGED", "IN_PROGRESS", "WAITING_ON_USER", "ESCALATED", "RESOLVED", "CLOSED"];
const priorities: Priority[] = ["LOW", "MEDIUM", "HIGH", "CRITICAL"];

function TicketsPage() {
  const tickets = useQuery({ queryKey: ["tickets"], queryFn: api.listTickets });
  const queues = useQuery({ queryKey: ["queues"], queryFn: api.listQueues });

  const [status, setStatus] = useState<TicketStatus | "ALL">("ALL");
  const [priority, setPriority] = useState<Priority | "ALL">("ALL");
  const [queueId, setQueueId] = useState<string>("ALL");
  const [q, setQ] = useState("");

  const filtered = useMemo(() => {
    return (tickets.data ?? []).filter((t) =>
      (status === "ALL" || t.status === status) &&
      (priority === "ALL" || t.priority === priority) &&
      (queueId === "ALL" || t.queueId === queueId) &&
      (!q || t.title.toLowerCase().includes(q.toLowerCase()) || t.key.toLowerCase().includes(q.toLowerCase()))
    );
  }, [tickets.data, status, priority, queueId, q]);

  return (
    <AppLayout>
      <PageHeader
        title="Ticket inbox"
        description="Triage incoming requests and route work to the right queue."
        actions={
          <Link to="/tickets/new" className="h-9 inline-flex items-center gap-1.5 px-3 rounded-md bg-primary text-primary-foreground text-sm font-medium">
            <Plus className="size-4" /> New ticket
          </Link>
        }
      />
      <div className="px-4 md:px-6 pb-8 space-y-4">
        <Card className="p-3 flex flex-wrap items-center gap-2">
          <div className="flex items-center text-xs text-muted-foreground gap-1.5 px-1">
            <Filter className="size-3.5" /> Filters
          </div>
          <input
            placeholder="Search title or ID…" value={q} onChange={(e) => setQ(e.target.value)}
            className="h-8 px-2.5 rounded-md border border-input text-sm bg-background min-w-[200px]"
          />
          <Select value={status} onChange={(v) => setStatus(v as TicketStatus | "ALL")} options={["ALL", ...statuses]} label="Status" />
          <Select value={priority} onChange={(v) => setPriority(v as Priority | "ALL")} options={["ALL", ...priorities]} label="Priority" />
          <Select
            value={queueId} onChange={setQueueId}
            options={["ALL", ...(queues.data ?? []).map((q) => q.id)]}
            renderLabel={(v) => v === "ALL" ? "All queues" : queues.data?.find((q) => q.id === v)?.name ?? v}
            label="Queue"
          />
          <div className="ml-auto text-xs text-muted-foreground">{filtered.length} result{filtered.length === 1 ? "" : "s"}</div>
        </Card>

        <Card className="overflow-hidden">
          {tickets.isLoading && <LoadingRows />}
          {tickets.isError && <ErrorState message="Could not load tickets." onRetry={() => tickets.refetch()} />}
          {tickets.isSuccess && filtered.length === 0 && (
            <EmptyState icon={Inbox} title="No tickets match" description="Try clearing filters or creating a new ticket." />
          )}
          {tickets.isSuccess && filtered.length > 0 && (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead className="bg-secondary/60 text-xs text-muted-foreground">
                  <tr className="text-left">
                    <th className="px-4 py-2.5 font-medium">ID</th>
                    <th className="px-4 py-2.5 font-medium">Subject</th>
                    <th className="px-4 py-2.5 font-medium">Status</th>
                    <th className="px-4 py-2.5 font-medium">Priority</th>
                    <th className="px-4 py-2.5 font-medium">Queue</th>
                    <th className="px-4 py-2.5 font-medium">SLA</th>
                    <th className="px-4 py-2.5 font-medium">Updated</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border">
                  {filtered.map((t) => {
                    const sla = slaRemaining(t.slaDueAt);
                    const queueName = queues.data?.find((q) => q.id === t.queueId)?.name ?? t.queueId;
                    return (
                      <tr key={t.id} className="hover:bg-secondary/40 cursor-pointer">
                        <td className="px-4 py-2.5 font-mono text-xs text-muted-foreground"><Link to="/tickets/$id" params={{ id: t.id }}>{t.key}</Link></td>
                        <td className="px-4 py-2.5"><Link to="/tickets/$id" params={{ id: t.id }} className="font-medium hover:underline">{t.title}</Link></td>
                        <td className="px-4 py-2.5"><Badge className={statusTone[t.status]}>{t.status.replace("_", " ")}</Badge></td>
                        <td className="px-4 py-2.5"><Badge className={priorityTone[t.priority]}>{t.priority}</Badge></td>
                        <td className="px-4 py-2.5 text-muted-foreground">{queueName}</td>
                        <td className={`px-4 py-2.5 text-xs ${sla.overdue ? "text-destructive font-medium" : "text-muted-foreground"}`}>{sla.label}</td>
                        <td className="px-4 py-2.5 text-xs text-muted-foreground">{relativeTime(t.updatedAt)}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </Card>
      </div>
    </AppLayout>
  );
}

function Select({ value, onChange, options, label, renderLabel }: {
  value: string; onChange: (v: string) => void; options: string[]; label: string;
  renderLabel?: (v: string) => string;
}) {
  return (
    <select
      value={value} onChange={(e) => onChange(e.target.value)}
      className="h-8 px-2 rounded-md border border-input text-xs bg-background"
      aria-label={label}
    >
      {options.map((o) => (
        <option key={o} value={o}>{renderLabel ? renderLabel(o) : o.replace("_", " ")}</option>
      ))}
    </select>
  );
}
