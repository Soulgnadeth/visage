import { readonly, ref } from 'vue'

export type ToastKind = 'success' | 'error' | 'info'

export interface Toast {
  id: number
  message: string
  kind: ToastKind
}

const toasts = ref<Toast[]>([])
let nextId = 1

export function useToast() {
  function dismiss(id: number): void {
    toasts.value = toasts.value.filter((toast) => toast.id !== id)
  }

  function show(
    message: string,
    kind: ToastKind = 'info',
    timeoutMs = 4000,
  ): number {
    const id = nextId++
    toasts.value = [...toasts.value, { id, message, kind }]
    if (timeoutMs > 0) {
      window.setTimeout(() => dismiss(id), timeoutMs)
    }
    return id
  }

  return {
    toasts: readonly(toasts),
    show,
    dismiss,
    success: (message: string) => show(message, 'success'),
    error: (message: string) => show(message, 'error'),
  }
}
