import { Avatar, AvatarFallback } from "@/components/ui/avatar"
import { format } from "date-fns"
import { formatCurrency } from "@/lib/utils"

interface RecentExpensesProps {
    data: any[]
}

export function RecentExpenses({ data }: RecentExpensesProps) {
    if (data.length === 0) {
        return <div className="text-sm text-muted-foreground">No recent transactions.</div>
    }

    return (
        <div className="space-y-8">
            {data.map((item) => (
                <div key={item.id} className="flex items-center">
                    <Avatar className="h-9 w-9">
                        <AvatarFallback>{item.category[0]}</AvatarFallback>
                    </Avatar>
                    <div className="ml-4 space-y-1">
                        <p className="text-sm font-medium leading-none">{item.description || item.category}</p>
                        <p className="text-xs text-muted-foreground">
                            {format(new Date(item.expense_date), "MMM d, yyyy")}
                        </p>
                    </div>
                    <div className="ml-auto font-medium">
                        -{formatCurrency(Number(item.amount))}
                    </div>
                </div>
            ))}
        </div>
    )
}
