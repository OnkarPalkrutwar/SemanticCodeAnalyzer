"use client"

import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover"
import { Calendar } from "@/components/ui/calendar"
import { cn } from "@/lib/utils"
import { CalendarIcon } from "lucide-react"
import { format } from "date-fns"
import { useState, useTransition } from "react"
import { addExpense, updateExpense } from "@/app/expenses/actions"
import { toast } from "sonner"
import { useRouter } from "next/navigation"

interface ExpenseFormProps {
    initialData?: {
        id: string
        amount: number
        category: string
        description: string | null
        payment_method: string | null
        expense_date: string
    }
}

export function ExpenseForm({ initialData }: ExpenseFormProps) {
    const [date, setDate] = useState<Date | undefined>(
        initialData ? new Date(initialData.expense_date) : new Date()
    )
    const [isPending, startTransition] = useTransition()
    const router = useRouter()

    async function clientAction(formData: FormData) {
        if (!date) {
            toast.error("Please select a date")
            return
        }
        formData.set('expense_date', format(date, 'yyyy-MM-dd'))

        startTransition(async () => {
            let result
            if (initialData) {
                result = await updateExpense(initialData.id, formData)
            } else {
                result = await addExpense(formData)
            }

            if (result?.error) {
                toast.error(result.error)
            } else {
                toast.success(initialData ? "Expense updated" : "Expense added")
                router.push('/expenses')
                router.refresh()
            }
        })
    }

    return (
        <Card className="w-full max-w-lg mx-auto">
            <CardHeader>
                <CardTitle>{initialData ? "Edit Expense" : "Add Expense"}</CardTitle>
                <CardDescription>{initialData ? "Update your expense details." : "Add a new expense to your list."}</CardDescription>
            </CardHeader>
            <form action={clientAction}>
                <CardContent className="grid gap-4">
                    <div className="grid gap-2">
                        <Label htmlFor="amount">Amount</Label>
                        <Input
                            id="amount"
                            name="amount"
                            type="number"
                            step="0.01"
                            placeholder="0.00"
                            required
                            defaultValue={initialData?.amount}
                        />
                    </div>

                    <div className="grid gap-2">
                        <Label htmlFor="category">Category</Label>
                        <Select name="category" required defaultValue={initialData?.category}>
                            <SelectTrigger>
                                <SelectValue placeholder="Select category" />
                            </SelectTrigger>
                            <SelectContent>
                                <SelectItem value="Food">Food</SelectItem>
                                <SelectItem value="Travel">Travel</SelectItem>
                                <SelectItem value="Shopping">Shopping</SelectItem>
                                <SelectItem value="Bills">Bills</SelectItem>
                                <SelectItem value="Rent">Rent</SelectItem>
                                <SelectItem value="Other">Other</SelectItem>
                            </SelectContent>
                        </Select>
                    </div>

                    <div className="grid gap-2">
                        <Label htmlFor="date">Date</Label>
                        <Popover>
                            <PopoverTrigger asChild>
                                <Button
                                    variant={"outline"}
                                    className={cn(
                                        "w-full justify-start text-left font-normal",
                                        !date && "text-muted-foreground"
                                    )}
                                >
                                    <CalendarIcon className="mr-2 h-4 w-4" />
                                    {date ? format(date, "PPP") : <span>Pick a date</span>}
                                </Button>
                            </PopoverTrigger>
                            <PopoverContent className="w-auto p-0">
                                <Calendar
                                    mode="single"
                                    selected={date}
                                    onSelect={setDate}
                                    initialFocus
                                />
                            </PopoverContent>
                        </Popover>
                    </div>

                    <div className="grid gap-2">
                        <Label htmlFor="payment_method">Payment Method</Label>
                        <Select name="payment_method" defaultValue={initialData?.payment_method || undefined}>
                            <SelectTrigger>
                                <SelectValue placeholder="Select method" />
                            </SelectTrigger>
                            <SelectContent>
                                <SelectItem value="Cash">Cash</SelectItem>
                                <SelectItem value="UPI">UPI</SelectItem>
                                <SelectItem value="Card">Card</SelectItem>
                            </SelectContent>
                        </Select>
                    </div>

                    <div className="grid gap-2">
                        <Label htmlFor="description">Description</Label>
                        <Input
                            id="description"
                            name="description"
                            placeholder="Short description"
                            defaultValue={initialData?.description || ''}
                        />
                    </div>
                </CardContent>
                <CardFooter>
                    <Button className="w-full" disabled={isPending}>
                        {isPending ? (initialData ? "Updating..." : "Adding...") : (initialData ? "Update Expense" : "Add Expense")}
                    </Button>
                </CardFooter>
            </form>
        </Card>
    )
}
