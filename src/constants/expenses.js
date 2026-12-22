export const EXPENSE_KINDS = {
  commission: { id: 'commission', label: 'Комиссия', color: '#4f46e5', soft_class: 'bg-indigo-50 text-indigo-700' },
  logistics: { id: 'logistics', label: 'Логистика', color: '#f59e0b', soft_class: 'bg-amber-50 text-amber-700' },
  ads: { id: 'ads', label: 'Реклама', color: '#e11d48', soft_class: 'bg-rose-50 text-rose-700' },
  other: { id: 'other', label: 'Прочее', color: '#64748b', soft_class: 'bg-slate-100 text-slate-700' },
}

export const EXPENSE_KIND_IDS = Object.keys(EXPENSE_KINDS)
