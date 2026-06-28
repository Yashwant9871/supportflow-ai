import { createFileRoute } from "@tanstack/react-router";
import { useQuery } from "@tanstack/react-query";
import { AppLayout, Card, LoadingRows, PageHeader } from "@/components/AppLayout";
import { api } from "@/lib/api";
import { FolderTree } from "lucide-react";

export const Route = createFileRoute("/categories")({
  head: () => ({ meta: [{ title: "Categories — SupportFlow AI" }] }),
  component: CategoriesPage,
});

function CategoriesPage() {
  const categories = useQuery({ queryKey: ["categories"], queryFn: api.listCategories });
  const tickets = useQuery({ queryKey: ["tickets"], queryFn: api.listTickets });

  return (
    <AppLayout>
      <PageHeader
        title="Categories & subcategories"
        description="Taxonomy used to classify tickets and drive routing rules."
      />
      <div className="px-4 md:px-6 pb-8">
        {categories.isLoading && <Card><LoadingRows /></Card>}
        {categories.isSuccess && (
          <div className="grid md:grid-cols-2 gap-4">
            {categories.data.map((c) => {
              const count = (tickets.data ?? []).filter((t) => t.categoryId === c.id).length;
              return (
                <Card key={c.id} className="p-5">
                  <div className="flex items-center gap-3">
                    <div className="size-9 rounded-md bg-accent/15 text-accent-foreground grid place-items-center"><FolderTree className="size-4.5" /></div>
                    <div className="flex-1">
                      <div className="font-semibold">{c.name}</div>
                      <div className="text-xs text-muted-foreground">{count} tickets · {c.subcategories.length} subcategories</div>
                    </div>
                  </div>
                  <div className="mt-4 flex flex-wrap gap-1.5">
                    {c.subcategories.map((s) => (
                      <span key={s} className="px-2 py-1 rounded-md bg-secondary text-xs">{s}</span>
                    ))}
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
