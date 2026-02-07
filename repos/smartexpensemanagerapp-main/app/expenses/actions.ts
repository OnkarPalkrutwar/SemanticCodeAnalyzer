'use server'

import { createClient } from '@/utils/supabase/server'
import { revalidatePath } from 'next/cache'
import { redirect } from 'next/navigation'

export async function addExpense(formData: FormData) {
    const supabase = await createClient()

    const { data: { user } } = await supabase.auth.getUser()
    if (!user) {
        return { error: "Unauthorized" }
    }

    const amount = formData.get('amount')
    const category = formData.get('category')
    const description = formData.get('description')
    const payment_method = formData.get('payment_method')
    const expense_date = formData.get('expense_date')

    if (!amount || !category || !expense_date) {
        return { error: "Missing required fields" }
    }

    const { error } = await supabase.from('expenses').insert({
        user_id: user.id,
        amount,
        category,
        description,
        payment_method,
        expense_date,
    })

    if (error) {
        return { error: error.message }
    }

    revalidatePath('/')
    revalidatePath('/expenses')
    return { success: true }
}

export async function updateExpense(id: string, formData: FormData) {
    const supabase = await createClient()
    const { data: { user } } = await supabase.auth.getUser()

    if (!user) return { error: "Unauthorized" }

    const amount = formData.get('amount')
    const category = formData.get('category')
    const description = formData.get('description')
    const payment_method = formData.get('payment_method')
    const expense_date = formData.get('expense_date')

    const { error } = await supabase.from('expenses').update({
        amount,
        category,
        description,
        payment_method,
        expense_date,
    }).eq('id', id).eq('user_id', user.id)

    if (error) {
        return { error: error.message }
    }

    revalidatePath('/')
    revalidatePath('/expenses')
    return { success: true }
}

export async function deleteExpense(id: string) {
    const supabase = await createClient()
    const { error } = await supabase.from('expenses').delete().eq('id', id)

    if (error) {
        return { error: error.message }
    }
    revalidatePath('/')
    revalidatePath('/expenses')
    return { success: true }
}
