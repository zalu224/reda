import { useState } from "react"
import { BrainCircuit, Route, ReceiptText, ShieldCheck, Sparkles, Truck } from "lucide-react"

import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Separator } from "@/components/ui/separator"

type AssistantSource = {
  doctype: string
  name: string
}

type AssistantResponse = {
  answer: string
  reason?: string | null
  confidence?: number
  sources?: AssistantSource[]
  next_actions?: string[]
}

const company = "Areda Pilot LLC"

const metrics = [
  { label: "Invoice Questions", value: "Live", detail: "Linked invoice now exists off the live delivery note" },
  { label: "Truck Visibility", value: "Manual", detail: "Trip status is recorded in ERP before telematics" },
  { label: "Automation Mode", value: "Draft", detail: "Financial execution still stays human-controlled" },
]

const automations = [
  { name: "Recurring invoice drafts", state: "Ready", note: "Policy-gated draft creation" },
  { name: "AR follow-up suggestions", state: "Next", note: "Recommendation-first, human-approved" },
  { name: "Truck status assistant", state: "Live", note: "Reads live Trip Status Update records" },
]

const assistantExamples = [
  "Where is invoice ACC-SINV-2026-00002?",
  "Why is invoice ACC-SINV-2026-00002 delayed?",
  "Where is truck 17?",
]

const initialResponse: AssistantResponse = {
  answer: "Assistant is ready for live pilot queries.",
  reason: "Use the seeded Phase 1 records to verify invoice and truck lookups against ERP data.",
  confidence: 0.9,
  sources: [
    { doctype: "Sales Invoice", name: "ACC-SINV-2026-00002" },
    { doctype: "Delivery Note", name: "MAT-DN-2026-00001" },
    { doctype: "Trip Status Update", name: "17" },
  ],
  next_actions: [
    "Ask for invoice status.",
    "Ask for truck 17.",
  ],
}

export default function App() {
  const [query, setQuery] = useState("Where is truck 17?")
  const [response, setResponse] = useState<AssistantResponse>(initialResponse)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function askAssistant(nextQuery?: string) {
    const activeQuery = nextQuery ?? query
    setQuery(activeQuery)
    setIsLoading(true)
    setError(null)

    try {
      const res = await fetch("/api/v1/assistant/query", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          company,
          query: activeQuery,
        }),
      })

      if (!res.ok) {
        throw new Error(`Assistant request failed with ${res.status}`)
      }

      const payload = (await res.json()) as AssistantResponse
      setResponse(payload)
    } catch (err) {
      const message = err instanceof Error ? err.message : "Unknown assistant error"
      setError(message)
      setResponse({
        answer: "Assistant request failed.",
        reason: "The frontend could not reach the local assistant gateway.",
        confidence: 0,
        sources: [],
        next_actions: [
          "Start the assistant gateway from the local demo launcher.",
          "Retry the query once the backend is running.",
        ],
      })
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <main className="grid-shell min-h-screen px-4 py-8 text-[var(--foreground)] sm:px-6 lg:px-10">
      <div className="mx-auto flex max-w-7xl flex-col gap-6">
        <section className="hero-glow overflow-hidden rounded-[36px] border border-white/10 bg-[var(--panel)] p-8 sm:p-10">
          <div className="flex flex-col gap-8 lg:flex-row lg:items-end lg:justify-between">
            <div className="max-w-3xl space-y-5">
              <Badge>Areda Private ERP</Badge>
              <div className="space-y-3">
                <h1 className="max-w-2xl text-4xl font-bold leading-tight sm:text-5xl">
                  Adaptive ERP for one pilot company, with live assistant retrieval already wired to ERP data.
                </h1>
                <p className="max-w-2xl text-base text-[var(--foreground-muted)] sm:text-lg">
                  ERPNext handles trusted operations. Adaptive ERP adds outbox events, office assistant
                  lookup, policy controls, and the scaffolding for learning and controlled autonomy.
                </p>
              </div>
            </div>

            <div className="grid gap-3 rounded-[28px] border border-white/10 bg-black/15 p-4 sm:min-w-[320px]">
              <div className="flex items-center justify-between">
                <span className="text-sm text-[var(--foreground-muted)]">Pilot posture</span>
                <span className="flex items-center gap-2 text-sm">
                  <span className="status-dot bg-[var(--success)]" />
                  Controlled autonomy
                </span>
              </div>
              <Separator />
              <div className="grid gap-2 text-sm">
                <div className="flex items-center justify-between">
                  <span>Company</span>
                  <span className="text-[var(--foreground-muted)]">{company}</span>
                </div>
                <div className="flex items-center justify-between">
                  <span>Deployment</span>
                  <span className="text-[var(--foreground-muted)]">Local private network</span>
                </div>
                <div className="flex items-center justify-between">
                  <span>Access Model</span>
                  <span className="text-[var(--foreground-muted)]">IP allowlist planned</span>
                </div>
                <div className="flex items-center justify-between">
                  <span>LLM Runtime</span>
                  <span className="text-[var(--foreground-muted)]">Ollama + Qwen3</span>
                </div>
                <div className="flex items-center justify-between">
                  <span>Knowledge Layer</span>
                  <span className="text-[var(--foreground-muted)]">Qdrant + Neo4j</span>
                </div>
                <div className="flex items-center justify-between">
                  <span>Truck Status</span>
                  <span className="text-[var(--foreground-muted)]">Manual trip updates first</span>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section className="grid gap-4 md:grid-cols-3">
          {metrics.map((metric) => (
            <Card key={metric.label}>
              <CardHeader>
                <CardDescription>{metric.label}</CardDescription>
                <CardTitle className="text-3xl">{metric.value}</CardTitle>
              </CardHeader>
              <CardContent className="text-sm text-[var(--foreground-muted)]">
                {metric.detail}
              </CardContent>
            </Card>
          ))}
        </section>

        <section className="grid gap-6 lg:grid-cols-[1.1fr_0.9fr]">
          <Card className="overflow-hidden">
            <CardHeader className="pb-4">
              <div className="flex items-center gap-3">
                <div className="rounded-2xl bg-[var(--accent)]/15 p-3 text-[var(--accent)]">
                  <BrainCircuit className="h-5 w-5" />
                </div>
                <div>
                  <CardTitle>Office Assistant</CardTitle>
                  <CardDescription>
                    Live pilot query surface for invoices, blockers, truck status, and next actions.
                  </CardDescription>
                </div>
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="rounded-[24px] border border-white/10 bg-black/10 p-4">
                <div className="mb-3 text-xs uppercase tracking-[0.2em] text-[var(--foreground-muted)]">
                  Ask the system
                </div>
                <div className="flex flex-col gap-3 sm:flex-row">
                  <Input value={query} onChange={(event) => setQuery(event.target.value)} />
                  <Button className="sm:min-w-[140px]" onClick={() => askAssistant()} disabled={isLoading}>
                    <Sparkles className="mr-2 h-4 w-4" />
                    {isLoading ? "Running" : "Ask"}
                  </Button>
                </div>
              </div>

              <div className="grid gap-3">
                {assistantExamples.map((example) => (
                  <button
                    key={example}
                    onClick={() => void askAssistant(example)}
                    className="rounded-[20px] border border-white/10 bg-white/6 px-4 py-3 text-left text-sm text-[var(--foreground-muted)] transition hover:bg-white/10 hover:text-[var(--foreground)]"
                  >
                    {example}
                  </button>
                ))}
              </div>

              <div className="rounded-[24px] border border-white/10 bg-[var(--panel-strong)] p-5">
                <div className="mb-2 flex items-center gap-2 text-sm font-medium">
                  <Truck className="h-4 w-4 text-[var(--warning)]" />
                  Live answer
                </div>
                <p className="text-sm leading-6">{response.answer}</p>
                {response.reason ? (
                  <p className="mt-3 text-sm leading-6 text-[var(--foreground-muted)]">{response.reason}</p>
                ) : null}
                {error ? <p className="mt-3 text-sm text-[var(--danger)]">{error}</p> : null}
                <div className="mt-4 flex flex-wrap gap-2 text-xs text-[var(--foreground-muted)]">
                  {response.sources?.map((source) => (
                    <span key={`${source.doctype}-${source.name}`} className="rounded-full border border-white/10 px-3 py-1">
                      {source.doctype}: {source.name}
                    </span>
                  ))}
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <div className="flex items-center gap-3">
                <div className="rounded-2xl bg-[var(--success)]/15 p-3 text-[var(--success)]">
                  <ShieldCheck className="h-5 w-5" />
                </div>
                <div>
                  <CardTitle>Automation Control Plane</CardTitle>
                  <CardDescription>
                    Every automation is policy-scoped, reviewable, and staged behind draft-first controls.
                  </CardDescription>
                </div>
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              {automations.map((automation) => (
                <div key={automation.name} className="rounded-[22px] border border-white/10 bg-black/10 p-4">
                  <div className="mb-2 flex items-center justify-between">
                    <div className="font-medium">{automation.name}</div>
                    <Badge>{automation.state}</Badge>
                  </div>
                  <div className="text-sm text-[var(--foreground-muted)]">{automation.note}</div>
                </div>
              ))}

              <div className="rounded-[22px] border border-dashed border-[var(--accent)]/40 bg-[var(--accent)]/8 p-4 text-sm text-[var(--foreground-muted)]">
                Financial postings remain human-controlled. Phase 1 stops at visibility, outbox capture,
                and safe operational lookup.
              </div>
            </CardContent>
          </Card>
        </section>

        <section className="grid gap-6 lg:grid-cols-2">
          <Card>
            <CardHeader>
              <div className="flex items-center gap-3">
                <div className="rounded-2xl bg-white/10 p-3 text-[var(--foreground)]">
                  <ReceiptText className="h-5 w-5" />
                </div>
                <div>
                  <CardTitle>Invoice Intelligence</CardTitle>
                  <CardDescription>
                    Reads the sales invoice created from the live delivery note and surfaces status and linked source records.
                  </CardDescription>
                </div>
              </div>
            </CardHeader>
            <CardContent className="space-y-3 text-sm text-[var(--foreground-muted)]">
              <div className="rounded-[20px] border border-white/10 bg-black/10 p-4">
                Submitted invoice `ACC-SINV-2026-00002` is linked to delivery note `MAT-DN-2026-00001`, and both submit events are recorded in `Outbox Event`.
              </div>
              <Button variant="secondary" onClick={() => void askAssistant("Where is invoice ACC-SINV-2026-00002?")}>
                Query Live Invoice
              </Button>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <div className="flex items-center gap-3">
                <div className="rounded-2xl bg-white/10 p-3 text-[var(--foreground)]">
                  <Route className="h-5 w-5" />
                </div>
                <div>
                  <CardTitle>Route and Truck Visibility</CardTitle>
                  <CardDescription>
                    Manual-first truck visibility backed by the `Trip Status Update` DocType.
                  </CardDescription>
                </div>
              </div>
            </CardHeader>
            <CardContent className="space-y-3 text-sm text-[var(--foreground-muted)]">
              <div className="rounded-[20px] border border-white/10 bg-black/10 p-4">
                Truck `17` has a live manual update in the pilot company, so the assistant can answer where it is before telematics hardware is installed.
              </div>
              <Button variant="secondary" onClick={() => void askAssistant("Where is truck 17?")}>
                Query Live Truck Status
              </Button>
            </CardContent>
          </Card>
        </section>
      </div>
    </main>
  )
}
