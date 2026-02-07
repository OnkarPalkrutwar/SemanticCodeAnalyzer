import { ExpenseForm } from "@/components/ExpenseForm"

export default function AddExpensePage() {
    return (
        <div className="space-y-6">
            <h2 className="text-3xl font-bold tracking-tight">Add Expense</h2>
            <ExpenseForm />
        </div>
    )
}
