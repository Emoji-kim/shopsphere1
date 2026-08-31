import { useState } from "react"
import { Helmet } from "react-helmet-async"
import { Link } from "react-router-dom"
import { useQuery } from "@tanstack/react-query"
import { Search } from "lucide-react"
import { customersApi } from "@/api/customers"
import { useDebouncedValue } from "@/hooks/useDebouncedValue"
import { Table, Thead, Th, Tbody, Td } from "@/components/admin/Table"
import { Badge } from "@/components/ui/Badge"
import { Button } from "@/components/ui/Button"
import { PageSpinner } from "@/components/ui/Spinner"

export function AdminCustomersPage() {
  const [search, setSearch] = useState("")
  const debouncedSearch = useDebouncedValue(search, 350)
  const [page, setPage] = useState(1)

  const { data, isLoading, isFetching } = useQuery({
    queryKey: ["admin", "customers", { search: debouncedSearch, page }],
    queryFn: () => customersApi.list({ search: debouncedSearch || undefined, page, per_page: 20 }),
  })

  return (
    <div>
      <Helmet>
        <title>Customers — ShopSphere Admin</title>
      </Helmet>

      <h1 className="mb-6 font-display text-2xl font-semibold text-ink">Customers</h1>

      <div className="relative mb-4 max-w-xs">
        <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-ink-soft" />
        <input
          value={search}
          onChange={(e) => {
            setSearch(e.target.value)
            setPage(1)
          }}
          placeholder="Search name, email, phone..."
          className="w-full rounded-lg border border-ink/10 bg-paper-raised py-2 pl-9 pr-3 text-sm focus:border-harbor focus:outline-none"
        />
      </div>

      {isLoading ? (
        <PageSpinner />
      ) : (
        <>
          <Table>
            <Thead>
              <Th>Name</Th>
              <Th>Email</Th>
              <Th>Phone</Th>
              <Th>Status</Th>
              <Th>Joined</Th>
              <Th className="text-right">.</Th>
            </Thead>
            <Tbody>
              {data?.items.map((customer) => (
                <tr key={customer.id} className={isFetching ? "opacity-60" : undefined}>
                  <Td className="font-medium text-ink">{customer.name}</Td>
                  <Td className="text-ink-soft">{customer.email}</Td>
                  <Td className="font-mono text-xs text-ink-soft">{customer.phone ?? "—"}</Td>
                  <Td>
                    <Badge tone={customer.is_active ? "jade" : "coral"}>{customer.is_active ? "Active" : "Suspended"}</Badge>
                  </Td>
                  <Td className="text-xs text-ink-soft">{new Date(customer.created_at).toLocaleDateString()}</Td>
                  <Td className="text-right">
                    <Link to={`/admin/customers/${customer.id}`} className="text-sm font-medium text-harbor hover:underline">
                      View
                    </Link>
                  </Td>
                </tr>
              ))}
            </Tbody>
          </Table>

          {data && data.pagination.total_pages > 1 && (
            <div className="mt-4 flex justify-center gap-2">
              <Button variant="outline" size="sm" disabled={!data.pagination.has_prev} onClick={() => setPage((p) => p - 1)}>
                Previous
              </Button>
              <span className="flex items-center px-2 text-sm text-ink-soft">
                Page {data.pagination.page} of {data.pagination.total_pages}
              </span>
              <Button variant="outline" size="sm" disabled={!data.pagination.has_next} onClick={() => setPage((p) => p + 1)}>
                Next
              </Button>
            </div>
          )}
        </>
      )}
    </div>
  )
}
