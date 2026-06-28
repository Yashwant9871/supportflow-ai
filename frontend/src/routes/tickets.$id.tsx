import { createFileRoute, Link, useNavigate } from "@tanstack/react-router";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { AppLayout, Badge, Card, ErrorState, PageHeader } from "@/components/AppLayout";
import { api } from "@/lib/api";
import type { Priority, TicketStatus } from "@/lib/api";
import { initials, priorityTone, relativeTime, slaRemaining, statusTone } from "@/lib/format";
import { useAuth } from "@/lib/auth";
import { ArrowLeft, Paperclip, Send } from "lucide-react";

export const Route = createFileRoute("/tickets/$id")({
  head: () => ({ meta: [{ title: "Ticket — SupportFlow AI" }] }),
  component: TicketDetail,
});

const statuses: TicketStatus[] = ["NEW", "TRIAGED", "IN_PROGRESS", "WAITING_ON_USER", "ESCALATED", "RESOLVED", "CLOSED"];
const priorities: Priority[] = ["LOW", "MEDIUM", "HIGH", "CRITICAL"];

function TicketDetail() {
  const { id } = Route.useParams();
  const { user } = useAuth();
  const navigate = useNavigate();
  const qc = useQueryClient();

  const ticket = useQuery({ queryKey: ["ticket", id], queryFn: () => api.getTicket(id) });
  const users = useQuery({ queryKey: ["users"], queryFn: api.listUsers });
  const queues = useQuery({ queryKey: ["queues"], queryFn: api.listQueues });
  const categories = useQuery({ queryKey: ["categories"], queryFn: api.listCategories });

  const slaRisk = useQuery({ queryKey: ["ticket-sla-risk", id], queryFn: () => api.getSlaRisk(id) });
  const recommendations = useQuery({ queryKey: ["ticket-recommendations", id], queryFn: () => api.getRecommendations(id) });
  const similarTickets = useQuery({ queryKey: ["ticket-similar", id], queryFn: () => api.getSimilar(id) });
  const kbSuggestions = useQuery({ queryKey: ["ticket-kb", id], queryFn: () => api.getKnowledgeSuggestions(id) });

  const update = useMutation({
    mutationFn: (patch: Partial<Parameters<typeof api.updateTicket>[1]>) => api.updateTicket(id, patch),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["ticket", id] });
      qc.invalidateQueries({ queryKey: ["tickets"] });
    },
  });

  const addNote = useMutation({
    mutationFn: (body: string) => api.addNote(id, user?.id ?? "u3", body),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["ticket", id] }),
  });

  const [note, setNote] = useState("");

  if (ticket.isLoading) {
    return <AppLayout><div className="p-10 text-sm text-muted-foreground">Loading ticket…</div></AppLayout>;
  }
  if (ticket.isError) {
    return <AppLayout><ErrorState message="Could not load ticket." onRetry={() => ticket.refetch()} /></AppLayout>;
  }
  if (!ticket.data) {
    return (
      <AppLayout>
        <div className="p-10 text-center">
          <div className="text-base font-medium">Ticket not found</div>
          <button onClick={() => navigate({ to: "/tickets" })} className="mt-3 text-sm text-primary">Back to inbox</button>
        </div>
      </AppLayout>
    );
  }

  const t = ticket.data;
  const requester = users.data?.find((u) => u.id === t.requesterId);
  const agent = users.data?.find((u) => u.id === t.assignedAgentId);
  const queue = queues.data?.find((q) => q.id === t.queueId);
  const category = categories.data?.find((c) => c.id === t.categoryId);
  const sla = slaRemaining(t.slaDueAt);

  return (
    <AppLayout>
      <PageHeader
        title={t.title}
        description={
          <span className="flex items-center gap-2 flex-wrap mt-1">
            <span className="font-mono text-xs">{t.key}</span>
            <Badge className={statusTone[t.status]}>{t.status.replace("_", " ")}</Badge>
            <Badge className={priorityTone[t.priority]}>{t.priority}</Badge>
            <span className={`text-xs ${sla.overdue ? "text-destructive font-medium" : "text-muted-foreground"}`}>SLA {sla.label}</span>
          </span>
        }
        actions={
          <Link to="/tickets" className="inline-flex items-center gap-1 text-sm text-muted-foreground hover:text-foreground">
            <ArrowLeft className="size-4" /> Back to inbox
          </Link>
        }
      />
      <div className="px-4 md:px-6 pb-8 grid lg:grid-cols-3 gap-4">
        {/* Main content */}
        <div className="lg:col-span-2 space-y-4">
          <Card className="p-5">
            <h3 className="text-xs uppercase tracking-wider text-muted-foreground mb-2">Description</h3>
            <p className="text-sm leading-relaxed whitespace-pre-wrap">{t.description}</p>
            {t.attachments.length > 0 && (
              <div className="mt-4 flex flex-wrap gap-2">
                {t.attachments.map((a) => (
                  <div key={a.id} className="inline-flex items-center gap-2 px-2.5 py-1.5 rounded-md border border-border text-xs">
                    <Paperclip className="size-3.5 text-muted-foreground" /> {a.name}
                    <span className="text-muted-foreground">· {a.size}</span>
                  </div>
                ))}
              </div>
            )}
          </Card>

          <Card>
            <div className="p-5 pb-2 flex items-center justify-between">
              <h3 className="text-sm font-semibold">Internal notes</h3>
              <span className="text-xs text-muted-foreground">Visible to agents only</span>
            </div>
            <div className="px-5 pb-3 space-y-3">
              {t.notes.length === 0 && <div className="text-xs text-muted-foreground py-3">No internal notes yet.</div>}
              {t.notes.map((n) => {
                const author = users.data?.find((u) => u.id === n.authorId);
                return (
                  <div key={n.id} className="flex gap-3">
                    <div
                      className="size-8 rounded-full grid place-items-center text-[11px] font-semibold text-white shrink-0"
                      style={{ background: author?.avatarColor ?? "oklch(0.5 0.05 250)" }}
                    >
                      {initials(author?.name ?? "??")}
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="text-xs"><span className="font-medium">{author?.name ?? "Unknown"}</span> · <span className="text-muted-foreground">{relativeTime(n.createdAt)}</span></div>
                      <div className="text-sm mt-1 bg-secondary/60 border border-border rounded-md px-3 py-2">{n.body}</div>
                    </div>
                  </div>
                );
              })}
            </div>
            <div className="border-t border-border p-3 flex gap-2">
              <input
                value={note} onChange={(e) => setNote(e.target.value)}
                onKeyDown={(e) => { if (e.key === "Enter" && note.trim()) { addNote.mutate(note); setNote(""); } }}
                placeholder="Add an internal note…"
                className="flex-1 h-10 px-3 rounded-md border border-input bg-background text-sm"
              />
              <button
                onClick={() => { if (note.trim()) { addNote.mutate(note); setNote(""); } }}
                className="h-10 px-3 rounded-md bg-primary text-primary-foreground text-sm inline-flex items-center gap-1.5"
              >
                <Send className="size-4" /> Post
              </button>
            </div>
          </Card>
        </div>

        {/* Sidebar */}
        <div className="space-y-4">
          <Card className="p-5 space-y-4">
            <SidebarRow label="Requester">
              {requester ? (
                <div className="flex items-center gap-2">
                  <div className="size-7 rounded-full grid place-items-center text-[11px] font-semibold text-white" style={{ background: requester.avatarColor }}>
                    {initials(requester.name)}
                  </div>
                  <div className="leading-tight">
                    <div className="text-sm font-medium">{requester.name}</div>
                    <div className="text-[11px] text-muted-foreground">{requester.team}</div>
                  </div>
                </div>
              ) : "—"}
            </SidebarRow>
            <SidebarRow label="Assigned agent">
              <select
                value={t.assignedAgentId ?? ""}
                onChange={(e) => update.mutate({ assignedAgentId: e.target.value || null })}
                className="w-full h-9 px-2 rounded-md border border-input text-sm bg-background"
              >
                <option value="">Unassigned</option>
                {users.data?.filter((u) => u.role === "AGENT").map((u) => (
                  <option key={u.id} value={u.id}>{u.name}</option>
                ))}
              </select>
            </SidebarRow>
            <SidebarRow label="Status">
              <select
                value={t.status}
                onChange={(e) => update.mutate({ status: e.target.value as TicketStatus })}
                className="w-full h-9 px-2 rounded-md border border-input text-sm bg-background"
              >
                {statuses.map((s) => <option key={s} value={s}>{s.replace("_", " ")}</option>)}
              </select>
            </SidebarRow>
            <SidebarRow label="Priority">
              <select
                value={t.priority}
                onChange={(e) => update.mutate({ priority: e.target.value as Priority })}
                className="w-full h-9 px-2 rounded-md border border-input text-sm bg-background"
              >
                {priorities.map((p) => <option key={p} value={p}>{p}</option>)}
              </select>
            </SidebarRow>
            <SidebarRow label="Queue">
              <select
                value={t.queueId}
                onChange={(e) => update.mutate({ queueId: e.target.value })}
                className="w-full h-9 px-2 rounded-md border border-input text-sm bg-background"
              >
                {queues.data?.map((q) => <option key={q.id} value={q.id}>{q.name}</option>)}
              </select>
            </SidebarRow>
          </Card>

          <Card className="p-5 space-y-2 text-xs">
            <Meta label="Category" value={`${category?.name ?? "—"} / ${t.subcategory}`} />
            <Meta label="Created" value={`${relativeTime(t.createdAt)}`} />
            <Meta label="Updated" value={`${relativeTime(t.updatedAt)}`} />
            <Meta label="SLA due" value={sla.label} tone={sla.overdue ? "destructive" : undefined} />
            <Meta label="Queue" value={queue?.name ?? "—"} />
          </Card>

          {/* SLA Risk Card */}
          {slaRisk.data && (
            <Card className="p-5 space-y-3">
              <div className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">SLA Risk Assessment</div>
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium">Risk Status:</span>
                <Badge className={
                  slaRisk.data.riskStatus === "Healthy" ? "bg-emerald-500/10 text-emerald-500 border-emerald-500/20" :
                  slaRisk.data.riskStatus === "Warning" ? "bg-amber-500/10 text-amber-500 border-amber-500/20" :
                  "bg-rose-500/10 text-rose-500 border-rose-500/20"
                }>
                  {slaRisk.data.riskStatus}
                </Badge>
              </div>
              <div className="text-2xl font-bold font-mono tracking-tight text-foreground">
                {slaRisk.data.countdownLabel}
              </div>
              <div className="text-[11px] text-muted-foreground">
                Evaluated dynamically based on queue workload, priority, and ticket age.
              </div>
            </Card>
          )}

          {/* Intelligence Recommendation Card */}
          {recommendations.data && ["ADMIN", "SUPPORT_MANAGER", "AGENT"].includes(user?.role ?? "") && (
            <Card className="p-5 space-y-3">
              <div className="text-xs font-semibold uppercase tracking-wider text-muted-foreground flex items-center gap-1.5">
                <span className="size-1.5 rounded-full bg-violet-500 animate-pulse" />
                Routing Recommendation
              </div>
              <div className="space-y-2 text-xs">
                <div className="flex justify-between border-b border-border/40 pb-1">
                  <span className="text-muted-foreground">Category:</span>
                  <span className="font-medium text-foreground">{recommendations.data.categoryName} / {recommendations.data.subcategory}</span>
                </div>
                <div className="flex justify-between border-b border-border/40 pb-1">
                  <span className="text-muted-foreground">Queue:</span>
                  <span className="font-medium text-foreground">{recommendations.data.queueName}</span>
                </div>
                <div className="flex justify-between border-b border-border/40 pb-1">
                  <span className="text-muted-foreground">Priority:</span>
                  <Badge variant="outline" className="text-[10px] py-0 px-1 border-violet-500/20 text-violet-500 bg-violet-500/5">
                    {recommendations.data.priority}
                  </Badge>
                </div>
              </div>
              <p className="text-[11px] text-muted-foreground bg-muted/30 p-2 rounded border border-border/40 leading-relaxed">
                <strong>Reason:</strong> {recommendations.data.reason}
              </p>
              <button
                onClick={() => {
                  if (!recommendations.data) return;
                  const payload: any = {
                    priority: recommendations.data.priority,
                    subcategory: recommendations.data.subcategory,
                  };
                  if (recommendations.data.categoryId) {
                    payload.categoryId = recommendations.data.categoryId;
                  }
                  if (recommendations.data.queueId) {
                    payload.queueId = recommendations.data.queueId;
                  }
                  update.mutate(payload);
                }}
                disabled={update.isPending}
                className="w-full h-8 rounded bg-violet-600 hover:bg-violet-700 disabled:opacity-50 text-white font-medium text-xs transition"
              >
                Apply suggestions
              </button>
            </Card>
          )}

          {/* Similar Tickets Panel */}
          {similarTickets.data && similarTickets.data.length > 0 && (
            <Card className="p-5 space-y-3">
              <div className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">Similar Tickets ({similarTickets.data.length})</div>
              <div className="divide-y divide-border/40">
                {similarTickets.data.map((st) => (
                  <div key={st.id} className="py-2.5 first:pt-0 last:pb-0 space-y-1">
                    <div className="flex items-center justify-between">
                      <Link to="/tickets/$id" params={{ id: st.id }} className="text-xs font-mono font-medium hover:underline text-primary">
                        {st.key}
                      </Link>
                      <span className="text-[10px] font-semibold text-emerald-500">
                        {Math.round(st.score * 100)}% Match
                      </span>
                    </div>
                    <div className="text-xs font-medium truncate text-foreground">{st.title}</div>
                    <div className="text-[10px] text-muted-foreground italic">
                      {st.matchReason}
                    </div>
                  </div>
                ))}
              </div>
            </Card>
          )}

          {/* Knowledge Suggestions Card */}
          {kbSuggestions.data && kbSuggestions.data.length > 0 && (
            <Card className="p-5 space-y-3">
              <div className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">Knowledge base suggestions</div>
              <div className="space-y-2">
                {kbSuggestions.data.map((art) => (
                  <div 
                    key={art.id} 
                    className="p-2.5 rounded border border-border/40 bg-muted/20 hover:bg-muted/40 transition cursor-pointer text-xs space-y-1"
                    onClick={() => alert(`Suggested SOP: ${art.title}\nCategory: ${art.category}\nMatch Reason: ${art.reason}`)}
                  >
                    <div className="font-semibold text-primary line-clamp-1">{art.title}</div>
                    <div className="text-[10px] text-muted-foreground flex items-center justify-between">
                      <span>{art.category}</span>
                      <span className="font-mono text-emerald-500 font-semibold">{Math.round(art.confidence * 100)}% match</span>
                    </div>
                  </div>
                ))}
              </div>
            </Card>
          )}
        </div>
      </div>
    </AppLayout>
  );
}

function SidebarRow({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div>
      <div className="text-[11px] uppercase tracking-wider text-muted-foreground mb-1.5">{label}</div>
      {children}
    </div>
  );
}

function Meta({ label, value, tone }: { label: string; value: string; tone?: "destructive" }) {
  return (
    <div className="flex justify-between gap-3">
      <span className="text-muted-foreground">{label}</span>
      <span className={`font-medium text-right ${tone === "destructive" ? "text-destructive" : ""}`}>{value}</span>
    </div>
  );
}
