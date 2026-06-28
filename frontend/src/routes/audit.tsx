import { createFileRoute } from "@tanstack/react-router";
import { useQuery } from "@tanstack/react-query";
import { AppLayout, Card, LoadingRows, PageHeader } from "@/components/AppLayout";
import { api } from "@/lib/api";
import { initials, relativeTime } from "@/lib/format";
import { ShieldCheck } from "lucide-react";

export const Route = createFileRoute("/audit")({
  head: () => ({ meta: [{ title: "Audit log — SupportFlow AI" }] }),
  component: AuditPage,
});

function AuditPage() {
  const events = useQuery({ queryKey: ["audit"], queryFn: api.listAudit });
  const users = useQuery({ queryKey: ["users"], queryFn: api.listUsers });

  return (
    <AppLayout>
      <PageHeader title="Audit log" description="Immutable record of every action across the support workspace." />
      <div className="px-4 md:px-6 pb-8">
        <Card>
          {events.isLoading && <LoadingRows />}
          {events.isSuccess && (
            <div className="divide-y divide-border">
              {events.data.map((e) => {
                const actor = users.data?.find((u) => u.id === e.actorId);
                return (
                  <div key={e.id} className="px-5 py-3 flex items-center gap-3">
                    <div className="size-8 rounded-full grid place-items-center text-[11px] font-semibold text-white" style={{ background: actor?.avatarColor ?? "oklch(0.5 0.05 250)" }}>
                      {initials(actor?.name ?? "??")}
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="text-sm">
                        <span className="font-medium">{actor?.name ?? "Unknown"}</span>{" "}
                        <span className="text-muted-foreground">·</span>{" "}
                        <span className="font-mono text-xs px-1.5 py-0.5 rounded bg-secondary">{e.action}</span>
                      </div>
                      <div className="text-xs text-muted-foreground mt-0.5">{e.detail}</div>
                    </div>
                    <div className="text-xs text-muted-foreground inline-flex items-center gap-1"><ShieldCheck className="size-3.5" /> {relativeTime(e.createdAt)}</div>
                  </div>
                );
              })}
            </div>
          )}
        </Card>
      </div>
    </AppLayout>
  );
}
