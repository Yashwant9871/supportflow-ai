import { createFileRoute } from "@tanstack/react-router";
import { useQuery } from "@tanstack/react-query";
import { AppLayout, Card, ErrorState, LoadingRows, PageHeader } from "@/components/AppLayout";
import { api } from "@/lib/api";
import { initials } from "@/lib/format";
import { Layers, Users } from "lucide-react";

export const Route = createFileRoute("/queues")({
  head: () => ({ meta: [{ title: "Queues — SupportFlow AI" }] }),
  component: QueuesPage,
});

function QueuesPage() {
  const queues = useQuery({ queryKey: ["queues"], queryFn: api.listQueues });
  const tickets = useQuery({ queryKey: ["tickets"], queryFn: api.listTickets });
  const users = useQuery({ queryKey: ["users"], queryFn: api.listUsers });

  return (
    <AppLayout>
      <PageHeader title="Queues" description="Routing destinations for incoming tickets. Membership determines who picks work up." />
      <div className="px-4 md:px-6 pb-8">
        {queues.isLoading && <Card><LoadingRows /></Card>}
        {queues.isError && <ErrorState message="Failed to load queues." onRetry={() => queues.refetch()} />}
        {queues.isSuccess && (
          <div className="grid md:grid-cols-2 xl:grid-cols-3 gap-4">
            {queues.data.map((q) => {
              const open = (tickets.data ?? []).filter((t) => t.queueId === q.id && !["RESOLVED", "CLOSED"].includes(t.status)).length;
              const members = (users.data ?? []).filter((u) => q.members.includes(u.id));
              return (
                <Card key={q.id} className="p-5">
                  <div className="flex items-start gap-3">
                    <div className="size-9 rounded-md bg-primary/10 text-primary grid place-items-center"><Layers className="size-4.5" /></div>
                    <div className="flex-1 min-w-0">
                      <div className="font-semibold">{q.name}</div>
                      <div className="text-xs text-muted-foreground mt-0.5">{q.description}</div>
                    </div>
                  </div>
                  <div className="mt-4 grid grid-cols-2 gap-3 text-sm">
                    <Stat label="Open tickets" value={open} />
                    <Stat label="Members" value={members.length} />
                  </div>
                  <div className="mt-4 pt-4 border-t border-border">
                    <div className="text-[11px] uppercase tracking-wider text-muted-foreground flex items-center gap-1.5"><Users className="size-3" /> Team</div>
                    <div className="mt-2 flex flex-wrap gap-2">
                      {members.length === 0 && <span className="text-xs text-muted-foreground">No members assigned.</span>}
                      {members.map((m) => (
                        <div key={m.id} className="inline-flex items-center gap-1.5 pl-1 pr-2 py-0.5 rounded-full bg-secondary text-xs">
                          <div className="size-5 rounded-full grid place-items-center text-[10px] font-semibold text-white" style={{ background: m.avatarColor }}>{initials(m.name)}</div>
                          {m.name}
                        </div>
                      ))}
                    </div>
                  </div>
                </Card>
              );
            })}
          </div>
        )}
      </div>
    </AppLayout>
  );
}

function Stat({ label, value }: { label: string; value: number | string }) {
  return (
    <div>
      <div className="text-xs text-muted-foreground">{label}</div>
      <div className="text-lg font-semibold mt-0.5">{value}</div>
    </div>
  );
}
