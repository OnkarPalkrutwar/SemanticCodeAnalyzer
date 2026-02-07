"use client"

import { Button } from "@/components/ui/button"
import { Download } from "lucide-react"

interface ExportButtonProps {
    data: any[]
}

export function ExportButton({ data }: ExportButtonProps) {
    const handleExport = () => {
        if (!data || data.length === 0) return

        const headers = Object.keys(data[0]).join(',')
        const rows = data.map(obj => Object.values(obj).map(v => `"${v}"`).join(','))
        const csvContent = "data:text/csv;charset=utf-8," + [headers, ...rows].join('\n')

        const encodedUri = encodeURI(csvContent)
        const link = document.createElement("a")
        link.setAttribute("href", encodedUri)
        link.setAttribute("download", `expenses_report_${new Date().toISOString().split('T')[0]}.csv`)
        document.body.appendChild(link)
        link.click()
        document.body.removeChild(link)
    }

    return (
        <Button variant="outline" onClick={handleExport} disabled={!data || data.length === 0}>
            <Download className="mr-2 h-4 w-4" />
            Export CSV
        </Button>
    )
}
