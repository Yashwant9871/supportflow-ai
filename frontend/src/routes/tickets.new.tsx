import { createFileRoute, useNavigate, Link } from "@tanstack/react-router";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState, useEffect } from "react";
import { AppLayout, Card, PageHeader } from "@/components/AppLayout";
import { api } from "@/lib/api";
import type { Priority } from "@/lib/api";
import { ArrowLeft } from "lucide-react";

export const Route = createFileRoute("/tickets/new")({
  head: () => ({ meta: [{ title: "New ticket — SupportFlow AI" }] }),
  component: NewTicket,
});

function NewTicket() {
  const navigate = useNavigate();
  const qc = useQueryClient();
  const queues = useQuery({ queryKey: ["queues"], queryFn: api.listQueues });
  const categories = useQuery({ queryKey: ["categories"], queryFn: api.listCategories });
  const users = useQuery({ queryKey: ["users"], queryFn: api.listUsers });

  const [form, setForm] = useState({
    title: "", description: "",
    requesterId: "", queueId: "", categoryId: "", subcategory: "",
    priority: "MEDIUM" as Priority, assignedAgentId: "",
  });

  const [duplicateCheck, setDuplicateCheck] = useState<any>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);

  const analyzeDraft = async () => {
    if (!form.title) return;
    setIsAnalyzing(true);
    try {
      const res = await api.checkDuplicates({
        title: form.title,
        description: form.description,
        categoryId: form.categoryId || undefined
      });
      setDuplicateCheck(res);
    } catch (e) {
      console.error(e);
    } finally {
      setIsAnalyzing(false);
    }
  };

  const applySuggestions = () => {
    if (!duplicateCheck) return;
    setForm(f => ({
      ...f,
      categoryId: duplicateCheck.suggestedCategoryId || f.categoryId,
      subcategory: duplicateCheck.suggestedSubcategory || f.subcategory,
      queueId: duplicateCheck.suggestedQueueId || f.queueId,
      priority: (duplicateCheck.suggestedPriority as Priority) || f.priority,
    }));
  };

  useEffect(() => {
    const firstReq = users.data?.find((u) => u.role === "REQUESTER")?.id || "";
    const firstQueue = queues.data?.[0]?.id || "";
    const firstCat = categories.data?.[0]?.id || "";
    
    setForm(f => ({
      ...f,
      requesterId: f.requesterId || firstReq,
      queueId: f.queueId || firstQueue,
      categoryId: f.categoryId || firstCat,
    }));
  }, [users.data, queues.data, categories.data]);

  const create = useMutation({
    mutationFn: () => api.createTicket({
      ...form,
      subcategory: form.subcategory || categories.data?.find((c) => c.id === form.categoryId)?.subcategories[0] || "",
      assignedAgentId: form.assignedAgentId || null,
    }),
    onSuccess: (t) => {
      qc.invalidateQueries({ queryKey: ["tickets"] });
      navigate({ to: "/tickets/$id", params: { id: t.id } });
    },
  });

  const currentCategory = categories.data?.find((c) => c.id === form.categoryId);

  return (
    <AppLayout>
      <PageHeader
        title="Create ticket"
        description="Capture a new request with all the context an agent needs."
        actions={
          <Link to="/tickets" className="inline-flex items-center gap-1 text-sm text-muted-foreground hover:text-foreground">
            <ArrowLeft className="size-4" /> Back to inbox
          </Link>
        }
      />
      <div className="px-4 md:px-6 pb-8 max-w-4xl">
        <form
          onSubmit={(e) => { e.preventDefault(); create.mutate(); }}
          className="grid lg:grid-cols-3 gap-4"
        >
          <Card className="lg:col-span-2 p-5 space-y-4">
            <Field label="Subject" required>
              <input
                required value={form.title}
                onChange={(e) => setForm({ ...form, title: e.target.value })}
                onBlur={analyzeDraft}
                placeholder="Short, descriptive summary of the issue"
                className="w-full h-10 px-3 rounded-md border border-input bg-background text-sm"
              />
            </Field>
            <Field label="Description" required>
              <textarea
                required value={form.description}
                onChange={(e) => setForm({ ...form, description: e.target.value })}
                onBlur={analyzeDraft}
                placeholder="Steps to reproduce, expected vs actual behavior, business impact…"
                rows={8}
                className="w-full px-3 py-2 rounded-md border border-input bg-background text-sm resize-y"
              />
            </Field>

            {isAnalyzing && (
              <div className="text-xs text-muted-foreground animate-pulse">
                Analyzing ticket draft for recommendations and duplicates...
              </div>
            )}

            {duplicateCheck?.potentialDuplicate && (
              <div className="p-4 rounded-md border border-rose-500/20 bg-rose-500/5 space-y-2">
                <div className="text-xs font-semibold text-rose-500 uppercase tracking-wider flex items-center gap-1.5">
                  <span>⚠️ Potential Duplicate Ticket Detected ({Math.round(duplicateCheck.duplicateScore * 100)}% match)</span>
                </div>
                <div className="text-xs text-foreground">
                  We found an existing active ticket <Link to="/tickets/$id" params={{ id: duplicateCheck.suggestedTicketId }} className="underline font-mono text-primary font-medium">{duplicateCheck.suggestedTicketKey}</Link> that seems very similar.
                </div>
                <p className="text-[11px] text-muted-foreground leading-relaxed">
                  <strong>Reason:</strong> {duplicateCheck.matchReason}
                </p>
              </div>
            )}

            {duplicateCheck?.suggestedCategoryName && (
              <div className="p-4 rounded-md border border-violet-500/20 bg-violet-500/5 space-y-3">
                <div className="text-xs font-semibold text-violet-500 uppercase tracking-wider flex items-center gap-1.5">
                  <span>💡 Intelligent Routing Suggestions</span>
                </div>
                <div className="grid grid-cols-2 gap-2 text-[11px] text-foreground">
                  <div><strong>Category:</strong> {duplicateCheck.suggestedCategoryName} / {duplicateCheck.suggestedSubcategory}</div>
                  <div><strong>Queue:</strong> {duplicateCheck.suggestedQueueName}</div>
                  <div><strong>Priority:</strong> {duplicateCheck.suggestedPriority}</div>
                </div>
                <p className="text-[11px] text-muted-foreground leading-relaxed">
                  <strong>Reason:</strong> {duplicateCheck.recommendationReason}
                </p>
                <button
                  type="button"
                  onClick={applySuggestions}
                  className="h-7 px-3 rounded bg-violet-600 hover:bg-violet-700 text-white font-medium text-[11px] transition"
                >
                  Apply suggestions
                </button>
              </div>
            )}

            <Field label="Attachments">
              <div className="border border-dashed border-border rounded-md px-4 py-6 text-center text-xs text-muted-foreground">
                Drag files here or click to upload. (Placeholder — wire to object storage)
              </div>
            </Field>
          </Card>

          <Card className="p-5 space-y-4 h-fit">
            <Field label="Requester">
              <select value={form.requesterId} onChange={(e) => setForm({ ...form, requesterId: e.target.value })} className={inputClass}>
                {users.data?.filter((u) => u.role === "REQUESTER").map((u) => (
                  <option key={u.id} value={u.id}>{u.name} — {u.team}</option>
                ))}
              </select>
            </Field>
            <Field label="Queue">
              <select value={form.queueId} onChange={(e) => setForm({ ...form, queueId: e.target.value })} className={inputClass}>
                {queues.data?.map((q) => <option key={q.id} value={q.id}>{q.name}</option>)}
              </select>
            </Field>
            <Field label="Category">
              <select
                value={form.categoryId}
                onChange={(e) => setForm({ ...form, categoryId: e.target.value, subcategory: "" })}
                className={inputClass}
              >
                {categories.data?.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
              </select>
            </Field>
            <Field label="Subcategory">
              <select value={form.subcategory} onChange={(e) => setForm({ ...form, subcategory: e.target.value })} className={inputClass}>
                <option value="">— Select —</option>
                {currentCategory?.subcategories.map((s) => <option key={s} value={s}>{s}</option>)}
              </select>
            </Field>
            <Field label="Priority">
              <select value={form.priority} onChange={(e) => setForm({ ...form, priority: e.target.value as Priority })} className={inputClass}>
                {(["LOW", "MEDIUM", "HIGH", "CRITICAL"] as Priority[]).map((p) => <option key={p} value={p}>{p}</option>)}
              </select>
            </Field>
            <Field label="Assign to agent (optional)">
              <select value={form.assignedAgentId} onChange={(e) => setForm({ ...form, assignedAgentId: e.target.value })} className={inputClass}>
                <option value="">— Unassigned (auto-route) —</option>
                {users.data?.filter((u) => u.role === "AGENT").map((u) => (
                  <option key={u.id} value={u.id}>{u.name}</option>
                ))}
              </select>
            </Field>
            <button
              type="submit"
              disabled={create.isPending}
              className="w-full h-10 rounded-md bg-primary text-primary-foreground text-sm font-medium hover:opacity-90 disabled:opacity-60"
            >
              {create.isPending ? "Creating…" : "Create ticket"}
            </button>
            {create.isError && <div className="text-xs text-destructive">Could not create ticket. Try again.</div>}
          </Card>
        </form>
      </div>
    </AppLayout>
  );
}

const inputClass = "w-full h-10 px-3 rounded-md border border-input bg-background text-sm";

function Field({ label, required, children }: { label: string; required?: boolean; children: React.ReactNode }) {
  return (
    <label className="block">
      <span className="text-xs font-medium">{label}{required && <span className="text-destructive ml-0.5">*</span>}</span>
      <div className="mt-1.5">{children}</div>
    </label>
  );
}
