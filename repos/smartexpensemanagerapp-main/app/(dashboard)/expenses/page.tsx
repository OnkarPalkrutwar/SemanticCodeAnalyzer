import { createClient } from "@/utils/supabase/server"
import { ExpensesList } from "@/components/ExpensesList"
import { redirect } from "next/navigation"

export default async function ExpensesPage({
    searchParams,
}: {
    searchParams: Promise<{
        search?: string
        category?: string
    }>
}) {
    const params = await searchParams
    const supabase = await createClient()
    const { data: { user } } = await supabase.auth.getUser()

    if (!user) redirect('/login')

    let query = supabase
        .from('expenses')
        .select('*')
        .eq('user_id', user.id)
        .order('expense_date', { ascending: false })
        .order('created_at', { ascending: false })

    if (params.search) {
        query = query.ilike('description', `%${params.search}%`)
    }

    if (params.category) {
        query = query.eq('category', params.category)
    }

    const { data: expenses, error } = await query

    if (error) {
        console.error(error)
        return <div>Error loading expenses</div>
    }

    return (
        <div className="space-y-6">
            <h2 className="text-3xl font-bold tracking-tight">Expenses</h2>
            <ExpensesList expenses={expenses || []} />
        </div>
    )
}
