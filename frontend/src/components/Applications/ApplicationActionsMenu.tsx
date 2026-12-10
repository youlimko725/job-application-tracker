import { EllipsisVertical } from "lucide-react"
import { useState } from "react"

import type { ApplicationPublic } from "@/client"
import { Button } from "@/components/ui/button"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import DeleteApplication from "../Applications/DeleteApplication"
import EditApplication from "../Applications/EditApplication"

interface ApplicationActionsMenuProps {
  application: ApplicationPublic
}

export const ApplicationActionsMenu = ({
  application,
}: ApplicationActionsMenuProps) => {
  const [open, setOpen] = useState(false)

  return (
    <DropdownMenu open={open} onOpenChange={setOpen}>
      <DropdownMenuTrigger asChild>
        <Button variant="ghost" size="icon">
          <EllipsisVertical />
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end">
        <EditApplication application={application} onSuccess={() => setOpen(false)} />
        <DeleteApplication id={application.id} onSuccess={() => setOpen(false)} />
      </DropdownMenuContent>
    </DropdownMenu>
  )
}
