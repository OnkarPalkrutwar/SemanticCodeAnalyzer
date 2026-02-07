import { createClient } from "@/utils/supabase/server"
import { DashboardStats } from "@/components/DashboardStats"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { redirect } from "next/navigation"
import { RecentExpenses } from "@/components/RecentExpenses"
import { CategoryChart } from "@/components/charts/CategoryChart"

export default async function DashboardPage() {
    const supabase = await createClient()
    const { data: { user } } = await supabase.auth.getUser()

    if (!user) {
        redirect('/login')
    }

    // Fetch expenses
    const { data: expenses, error } = await supabase
        .from('expenses')
        .select('*')
        .eq('user_id', user.id)
        .order('expense_date', { ascending: false })
        .order('created_at', { ascending: false })

    if (error) {
        console.error(error)
        return <div>Error loading expenses</div>
    }

    const today = new Date().toISOString().split('T')[0]
    const currentMonth = new Date().getMonth()
    const currentYear = new Date().getFullYear()

    const totalToday = expenses
        .filter(e => e.expense_date === today)
        .reduce((sum, e) => sum + Number(e.amount), 0)

    const totalMonth = expenses
        .filter(e => {
            const d = new Date(e.expense_date)
            return d.getMonth() === currentMonth && d.getFullYear() === currentYear
        })
        .reduce((sum, e) => sum + Number(e.amount), 0)

    const totalAllTime = expenses.reduce((sum, e) => sum + Number(e.amount), 0)

    // Chart Data
    const categoryDataMap = expenses.reduce((acc: any, curr) => {
        if (!acc[curr.category]) {
            acc[curr.category] = 0
        }
        acc[curr.category] += Number(curr.amount)
        return acc
    }, {})

    const categoryData = Object.keys(categoryDataMap).map(cat => ({
        name: cat,
        value: categoryDataMap[cat],
        color: ''
    }))

    const recentExpenses = expenses.slice(0, 5)

    return (
        <div className="flex-1 space-y-4">
            <h2 className="text-3xl font-bold tracking-tight">Dashboard</h2>
            <DashboardStats
                totalMonth={totalMonth}
                totalToday={totalToday}
                totalExpenses={totalAllTime}
            />

            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-7">
                <Card className="col-span-4">
                    <CardHeader>
                        <CardTitle>Recent Expenses</CardTitle>
                    </CardHeader>
                    <CardContent>
                        <RecentExpenses data={recentExpenses} />
                    </CardContent>
                </Card>

                <CategoryChart data={categoryData} />
            </div>
        </div>
    )
}
