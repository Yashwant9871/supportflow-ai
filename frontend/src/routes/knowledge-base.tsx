import { createFileRoute } from "@tanstack/react-router";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { AppLayout, Card, EmptyState, LoadingRows, PageHeader } from "@/components/AppLayout";
import { api } from "@/lib/api";
import { relativeTime } from "@/lib/format";
import { BookOpen, Search, Sparkles } from "lucide-react";

export const Route = createFileRoute("/knowledge-base")({
  head: () => ({ meta: [{ title: "Knowledge base — SupportFlow AI" }] }),
  component: KBPage,
});

function KBPage() {
  const kb = useQuery({ queryKey: ["kb"], queryFn: api.listKB });
  const [q, setQ] = useState("");
  const filtered = (kb.data ?? []).filter((a) =>
    !q || a.title.toLowerCase().includes(q.toLowerCase()) || a.category.toLowerCase().includes(q.toLowerCase()),
  );

  return (
    <AppLayout>
      <PageHeader title="Knowledge base" description="Internal playbooks and self-serve articles agents reference during triage." />
      <div className="px-4 md:px-6 pb-8 space-y-4">
        <Card className="p-5 bg-gradient-to-r from-primary/5 to-accent/10 border-accent/20">
          <div className="flex items-start gap-3">
            <div className="size-9 rounded-md bg-accent/20 text-accent-foreground grid place-items-center"><Sparkles className="size-4.5" /></div>
            <div>
              <div className="font-semibold">AI-assisted suggestions coming soon</div>
              <div className="text-sm text-muted-foreground mt-1">
                Agents will see KB articles auto-recommended on each ticket based on category and similarity. Currently disabled — articles are browse-only.
              </div>
            </div>
          </div>
        </Card>

        <Card className="p-3 flex items-center gap-2">
          <Search className="size-4 text-muted-foreground ml-2" />
          <input
            placeholder="Search articles…" value={q} onChange={(e) => setQ(e.target.value)}
            className="flex-1 h-9 px-1 text-sm bg-transparent focus:outline-none"
          />
        </Card>

        {kb.isLoading && <Card><LoadingRows /></Card>}
        {kb.isSuccess && filtered.length === 0 && <Card><EmptyState icon={BookOpen} title="No articles" description="No results match your search." /></Card>}
        {kb.isSuccess && filtered.length > 0 && (
          <div className="grid md:grid-cols-2 gap-4">
            {filtered.map((a) => (
              <Card key={a.id} className="p-5 hover:border-primary/30 transition-colors cursor-pointer">
                <div className="text-[11px] uppercase tracking-wider text-muted-foreground">{a.category}</div>
                <div className="font-semibold mt-1">{a.title}</div>
                <p className="text-sm text-muted-foreground mt-2 line-clamp-2">{a.excerpt}</p>
                <div className="mt-3 flex items-center justify-between text-[11px] text-muted-foreground">
                  <span>Updated {relativeTime(a.updatedAt)}</span>
                  <span>{a.views.toLocaleString()} views</span>
                </div>
              </Card>
            ))}
          </div>
        )}
      </div>
    </AppLayout>
  );
}
