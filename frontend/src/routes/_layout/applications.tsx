import { useSuspenseQuery } from "@tanstack/react-query"
import { createFileRoute } from "@tanstack/react-router"
import { Search } from "lucide-react"
import { Suspense } from "react"

import { ApplicationsService } from "@/client"
import { DataTable } from "@/components/Common/DataTable"
import AddApplication from "@/components/Applications/AddApplication"
import { columns } from "@/components/Applications/columns"
import PendingApplications from "@/components/Pending/PendingApplications"

function getApplicationsQueryOptions() {
  return {
    queryFn: async () =>
      (await ApplicationsService.readApplications({ query: { skip: 0, limit: 100 } }))
        .data,
    queryKey: ["applications"],
  }
}

export const Route = createFileRoute("/_layout/applications")({
  component: Applications,
  head: () => ({
    meta: [
      {
        title: "Applications - Job Tracker App",
      },
    ],
  }),
})

function ApplicationsTableContent() {
  const { data: applications } = useSuspenseQuery(getApplicationsQueryOptions())

  if (applications.data.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center text-center py-12">
        <div className="rounded-full bg-muted p-4 mb-4">
          <Search className="h-8 w-8 text-muted-foreground" />
        </div>
        <h3 className="text-lg font-semibold">
          You don't have any applications yet
        </h3>
        <p className="text-muted-foreground">
          Add a new application to get started
        </p>
      </div>
    )
  }

  return <DataTable columns={columns} data={applications.data} />
}

function ApplicationsTable() {
  return (
    <Suspense fallback={<PendingApplications />}>
      <ApplicationsTableContent />
    </Suspense>
  )
}

function Applications() {
  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Applications</h1>
          <p className="text-muted-foreground">
            Create and manage your job applications
          </p>
        </div>
        <AddApplication />
      </div>
      <ApplicationsTable />
    </div>
  )
}
