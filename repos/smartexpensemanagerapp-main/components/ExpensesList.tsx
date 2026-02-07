"use client"

import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Edit, Trash2, Search, Filter } from "lucide-react"
import { format } from "date-fns"
import { useTransition } from "react"
import { deleteExpense } from "@/app/expenses/actions"
import { toast } from "sonner"
import Link from "next/link"
import { useRouter, useSearchParams } from "next/navigation"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { formatCurrency } from "@/lib/utils"

interface Expense {
    id: string
    amount: number
    category: string
    description: string | null
    payment_method: string | null
    expense_date: string
}

interface ExpensesListProps {
    expenses: Expense[]
}

export function ExpensesList({ expenses }: ExpensesListProps) {
    const [isPending, startTransition] = useTransition()
    const router = useRouter()
    const searchParams = useSearchParams()

    const handleDelete = (id: string) => {
        if (confirm("Are you sure you want to delete this expenses?")) {
            startTransition(async () => {
                const result = await deleteExpense(id)
                if (result?.error) {
                    toast.error(result.error)
                } else {
                    toast.success("Expense deleted")
                }
            })
        }
    }

    const handleSearch = (term: string) => {
        const params = new URLSearchParams(searchParams)
        if (term) {
            params.set('search', term)
        } else {
            params.delete('search')
        }
        router.push(`/expenses?${params.toString()}`)
    }

    const handleCategoryFilter = (category: string) => {
        const params = new URLSearchParams(searchParams)
        if (category && category !== 'all') {
            params.set('category', category)
        } else {
            params.delete('category')
        }
        router.push(`/expenses?${params.toString()}`)
    }

    // Sort expenses by latest date locally (or could be server side sorted)
    // The requirement says "Sort by latest date" - usually default.
    // We'll rely on server for main sort, but visual indication is good.

    return (
        <div className="space-y-4">
            <div className="flex flex-col sm:flex-row gap-4 justify-between">
                <div className="relative w-full sm:w-72">
                    <Search className="absolute left-2 top-2.5 h-4 w-4 text-muted-foreground" />
                    <Input
                        placeholder="Search description..."
                        className="pl-8"
                        defaultValue={searchParams.get('search') || ''}
                        onChange={(e) => handleSearch(e.target.value)}
                    />
                </div>
                <div className="flex gap-2">
                    <Select defaultValue={searchParams.get('category') || 'all'} onValueChange={handleCategoryFilter}>
                        <SelectTrigger className="w-[180px]">
                            <SelectValue placeholder="Category" />
                        </SelectTrigger>
                        <SelectContent>
                            <SelectItem value="all">All Categories</SelectItem>
                            <SelectItem value="Food">Food</SelectItem>
                            <SelectItem value="Travel">Travel</SelectItem>
                            <SelectItem value="Shopping">Shopping</SelectItem>
                            <SelectItem value="Bills">Bills</SelectItem>
                            <SelectItem value="Rent">Rent</SelectItem>
                            <SelectItem value="Other">Other</SelectItem>
                        </SelectContent>
                    </Select>
                </div>
            </div>

            <div className="rounded-md border">
                <Table>
                    <TableHeader>
                        <TableRow>
                            <TableHead>Date</TableHead>
                            <TableHead>Category</TableHead>
                            <TableHead>Description</TableHead>
                            <TableHead>Payment</TableHead>
                            <TableHead className="text-right">Amount</TableHead>
                            <TableHead className="text-right">Actions</TableHead>
                        </TableRow>
                    </TableHeader>
                    <TableBody>
                        {expenses.length === 0 ? (
                            <TableRow>
                                <TableCell colSpan={6} className="text-center py-10 text-muted-foreground">
                                    No expenses found.
                                </TableCell>
                            </TableRow>
                        ) : (
                            expenses.map((expense) => (
                                <TableRow key={expense.id}>
                                    <TableCell>{format(new Date(expense.expense_date), "MMM d, yyyy")}</TableCell>
                                    <TableCell>
                                        <span className="inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold transition-colors focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2 border-transparent bg-secondary text-secondary-foreground hover:bg-secondary/80">
                                            {expense.category}
                                        </span>
                                    </TableCell>
                                    <TableCell>{expense.description}</TableCell>
                                    <TableCell>{expense.payment_method}</TableCell>
                                    <TableCell className="text-right font-medium">
                                        {formatCurrency(Number(expense.amount))}
                                    </TableCell>
                                    <TableCell className="text-right">
                                        <div className="flex justify-end gap-2">
                                            <Link href={`/expenses/${expense.id}/edit`}>
                                                <Button variant="ghost" size="icon">
                                                    <Edit className="h-4 w-4" />
                                                </Button>
                                            </Link>
                                            <Button
                                                variant="ghost"
                                                size="icon"
                                                className="text-destructive hover:text-destructive"
                                                onClick={() => handleDelete(expense.id)}
                                            >
                                                <Trash2 className="h-4 w-4" />
                                            </Button>
                                        </div>
                                    </TableCell>
                                </TableRow>
                            ))
                        )}
                    </TableBody>
                </Table>
            </div>
        </div>
    )
}
