import { createFileRoute } from "@tanstack/react-router";
import { useQuery } from "@tanstack/react-query";
import { AppLayout, Badge, Card, LoadingRows, PageHeader } from "@/components/AppLayout";
import { api } from "@/lib/api";
import { initials } from "@/lib/format";
import type { Role } from "@/lib/api";

export const Route = createFileRoute("/users")({
  head: () => ({ meta: [{ title: "Users — SupportFlow AI" }] }),
  component: UsersPage,
});

const roleTone: Record<Role, string> = {
  ADMIN: "bg-destructive/10 text-destructive border-destructive/30",
  SUPPORT_MANAGER: "bg-primary/10 text-primary border-primary/30",
  AGENT: "bg-info/10 text-info border-info/30",
  REQUESTER: "bg-muted text-muted-foreground border-border",
};

function UsersPage() {
  const users = useQuery({ queryKey: ["users"], queryFn: api.listUsers });

  return (
    <AppLayout>
      <PageHeader title="Users" description="Workspace members. Manage roles, teams, and queue membership." />
      <div className="px-4 md:px-6 pb-8">
        <Card>
          {users.isLoading && <LoadingRows />}
          {users.isSuccess && (
            <table className="w-full text-sm">
              <thead className="bg-secondary/60 text-xs text-muted-foreground">
                <tr className="text-left">
                  <th className="px-4 py-2.5 font-medium">Name</th>
                  <th className="px-4 py-2.5 font-medium">Email</th>
                  <th className="px-4 py-2.5 font-medium">Team</th>
                  <th className="px-4 py-2.5 font-medium">Role</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {users.data.map((u) => (
                  <tr key={u.id} className="hover:bg-secondary/40">
                    <td className="px-4 py-3 flex items-center gap-3">
                      <div className="size-8 rounded-full grid place-items-center text-[11px] font-semibold text-white" style={{ background: u.avatarColor }}>
                        {initials(u.name)}
                      </div>
                      <span className="font-medium">{u.name}</span>
                    </td>
                    <td className="px-4 py-3 text-muted-foreground">{u.email}</td>
                    <td className="px-4 py-3">{u.team ?? "—"}</td>
                    <td className="px-4 py-3"><Badge className={roleTone[u.role]}>{u.role.replace("_", " ")}</Badge></td>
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
