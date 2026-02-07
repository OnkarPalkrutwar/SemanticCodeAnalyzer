import { createClient } from "@/utils/supabase/server"
import { ExpenseForm } from "@/components/ExpenseForm"
import { redirect, notFound } from "next/navigation"

export default async function EditExpensePage({
    params
}: {
    params: Promise<{ id: string }>
}) {
    const { id } = (await params)
    const supabase = await createClient()
    const { data: { user } } = await supabase.auth.getUser()

    if (!user) redirect('/login')

    const { data: expense } = await supabase
        .from('expenses')
        .select('*')
        .eq('id', id)
        .eq('user_id', user.id)
        .single()

    if (!expense) {
        return notFound()
    }

    return (
        <div className="space-y-6">
            <h2 className="text-3xl font-bold tracking-tight">Edit Expense</h2>
            <ExpenseForm initialData={expense} />
        </div>
    )
}
