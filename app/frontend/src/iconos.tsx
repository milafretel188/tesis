// Íconos de la interfaz (lucide-react) asociados a los tipos de comida.
import { Apple, Coffee, Moon, Soup, type LucideIcon } from 'lucide-react'

const ICONO_COMIDA: Record<string, LucideIcon> = { desayuno: Coffee, almuerzo: Soup, refrigerio: Apple, cena: Moon }

export function BurbujaComida({ tipo }: { tipo: string }) {
  const Icono = ICONO_COMIDA[tipo] ?? Soup
  return <span className={`burbuja ${tipo}`} aria-hidden="true"><Icono /></span>
}
