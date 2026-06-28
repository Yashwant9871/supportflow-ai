import { createFileRoute } from "@tanstack/react-router";
import { AppLayout, Card, PageHeader } from "@/components/AppLayout";
import { useAuth } from "@/lib/auth";
import { initials } from "@/lib/format";

export const Route = createFileRoute("/settings")({
  head: () => ({ meta: [{ title: "Settings — SupportFlow AI" }] }),
  component: SettingsPage,
});

function SettingsPage() {
  const { user } = useAuth();
  if (!user) return null;

  return (
    <AppLayout>
      <PageHeader title="Settings" description="Workspace and personal preferences." />
      <div className="px-4 md:px-6 pb-8 grid lg:grid-cols-3 gap-4 max-w-5xl">
        <Card className="p-5 lg:col-span-2">
          <h3 className="text-sm font-semibold">Profile</h3>
          <div className="mt-4 flex items-center gap-4">
            <div className="size-14 rounded-full grid place-items-center text-base font-semibold text-white" style={{ background: user.avatarColor }}>
              {initials(user.name)}
            </div>
            <div>
              <div className="font-medium">{user.name}</div>
              <div className="text-sm text-muted-foreground">{user.email}</div>
              <div className="text-xs text-muted-foreground mt-0.5">{user.role.replace("_", " ")} · {user.team ?? "No team"}</div>
            </div>
          </div>
          <div className="grid sm:grid-cols-2 gap-4 mt-6">
            <Setting label="Display name" defaultValue={user.name} />
            <Setting label="Email" defaultValue={user.email} />
            <Setting label="Team" defaultValue={user.team ?? ""} />
            <Setting label="Time zone" defaultValue="America/New_York" />
          </div>
        </Card>

        <Card className="p-5 space-y-4">
          <h3 className="text-sm font-semibold">Notifications</h3>
          <Toggle label="New ticket assigned to me" defaultChecked />
          <Toggle label="SLA breach warnings" defaultChecked />
          <Toggle label="Mentions in internal notes" defaultChecked />
          <Toggle label="Daily digest email" />
        </Card>

        <Card className="p-5 lg:col-span-3">
          <h3 className="text-sm font-semibold">Workspace</h3>
          <div className="grid sm:grid-cols-3 gap-4 mt-4">
            <Setting label="Workspace name" defaultValue="Northstar Industries" />
            <Setting label="Primary support hours" defaultValue="08:00 – 20:00 UTC" />
            <Setting label="Ticket ID prefix" defaultValue="SF" />
          </div>
        </Card>
      </div>
    </AppLayout>
  );
}

function Setting({ label, defaultValue }: { label: string; defaultValue: string }) {
  return (
    <label className="block">
      <span className="text-xs font-medium">{label}</span>
      <input defaultValue={defaultValue} className="mt-1.5 w-full h-10 px-3 rounded-md border border-input bg-background text-sm" />
    </label>
  );
}

function Toggle({ label, defaultChecked }: { label: string; defaultChecked?: boolean }) {
  return (
    <label className="flex items-center justify-between gap-3 text-sm">
      <span>{label}</span>
      <input type="checkbox" defaultChecked={defaultChecked} className="size-4 accent-primary" />
    </label>
  );
}
