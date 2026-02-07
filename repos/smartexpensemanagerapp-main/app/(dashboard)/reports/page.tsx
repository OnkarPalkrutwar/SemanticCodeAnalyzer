import { createClient } from "@/utils/supabase/server"
import { CategoryChart } from "@/components/charts/CategoryChart"
import { ExportButton } from "@/components/ExportButton"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { redirect } from "next/navigation"

export default async function ReportsPage() {
    const supabase = await createClient()
    const { data: { user } } = await supabase.auth.getUser()

    if (!user) redirect('/login')

    const { data: expenses, error } = await supabase
        .from('expenses')
        .select('category, amount, expense_date, description, payment_method')
        .eq('user_id', user.id)

    if (error) {
        return <div>Error loading reports</div>
    }

    // Aggregate for Category Chart
    const categoryDataMap = expenses.reduce((acc: any, curr) => {
        if (!acc[curr.category]) {
            acc[curr.category] = 0
        }
        acc[curr.category] += Number(curr.amount)
        return acc
    }, {})

    const categoryData: { name: string; value: number; color: string }[] = Object.keys(categoryDataMap).map(cat => ({
        name: cat,
        value: categoryDataMap[cat],
        color: '' // Assigned in component
    }))

    return (
        <div className="space-y-6">
            <div className="flex items-center justify-between">
                <h2 className="text-3xl font-bold tracking-tight">Reports</h2>
                <ExportButton data={expenses} />
            </div>

            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-2">
                <CategoryChart data={categoryData} />
                {/* Placeholder for another chart (e.g. Monthly Trend) */}
                <Card>
                    <CardHeader>
                        <CardTitle>Monthly Trend</CardTitle>
                    </CardHeader>
                    <CardContent className="h-[300px] flex items-center justify-center text-muted-foreground">
                        {/* Implement LineChart here if needed */}
                        Coming Soon
                    </CardContent>
                </Card>
            </div>
        </div>
    )
}
