import { createFileRoute } from "@tanstack/react-router";
import { useQuery } from "@tanstack/react-query";
import { AppLayout, Badge, Card, LoadingRows, PageHeader } from "@/components/AppLayout";
import { api } from "@/lib/api";
import { priorityTone } from "@/lib/format";
import { Timer } from "lucide-react";

export const Route = createFileRoute("/sla")({
  head: () => ({ meta: [{ title: "SLA Rules — SupportFlow AI" }] }),
  component: SLAPage,
});

function formatMins(m: number) {
  if (m < 60) return `${m} min`;
  const h = Math.floor(m / 60);
  return h < 24 ? `${h}h` : `${Math.round(h / 24)}d`;
}

function SLAPage() {
  const rules = useQuery({ queryKey: ["sla"], queryFn: api.listSLARules });

  return (
    <AppLayout>
      <PageHeader title="SLA rules" description="Service-level commitments by priority and category. Breach risk powers triage." />
      <div className="px-4 md:px-6 pb-8">
        <Card>
          {rules.isLoading && <LoadingRows />}
          {rules.isSuccess && (
            <table className="w-full text-sm">
              <thead className="bg-secondary/60 text-xs text-muted-foreground">
                <tr className="text-left">
                  <th className="px-4 py-2.5 font-medium">Rule</th>
                  <th className="px-4 py-2.5 font-medium">Priority</th>
                  <th className="px-4 py-2.5 font-medium">First response</th>
                  <th className="px-4 py-2.5 font-medium">Resolution</th>
                  <th className="px-4 py-2.5 font-medium">Applies to</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {rules.data.map((r) => (
                  <tr key={r.id}>
                    <td className="px-4 py-3 font-medium flex items-center gap-2"><Timer className="size-4 text-muted-foreground" /> {r.name}</td>
                    <td className="px-4 py-3"><Badge className={priorityTone[r.priority]}>{r.priority}</Badge></td>
                    <td className="px-4 py-3">{formatMins(r.firstResponseMins)}</td>
                    <td className="px-4 py-3">{formatMins(r.resolutionMins)}</td>
                    <td className="px-4 py-3 text-muted-foreground">{r.appliesTo}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </Card>
      </div>
    </AppLayout>
  );
}
