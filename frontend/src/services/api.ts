import type {
  CostDashboard,
  LatencyDashboard,
  Overview,
  ProviderFilters,
  Providers,
  RequestRecord,
  SimulationSelection
} from "../types/api";

const API_BASE = import.meta.env.VITE_API_BASE ?? "http://localhost:8000";

async function getJson<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`);
  if (!response.ok) {
    throw new Error(`API request failed: ${response.status}`);
  }
  return response.json();
}

function filterQuery(
  filters: ProviderFilters,
  simulation?: SimulationSelection,
  includeAllSimulations = false
): string {
  const params = new URLSearchParams();
  if (filters.stt_provider) params.set("stt_provider", filters.stt_provider);
  if (filters.llm_provider) params.set("llm_provider", filters.llm_provider);
  if (filters.tts_provider) params.set("tts_provider", filters.tts_provider);
  if (simulation) {
    params.set("simulate_stt_provider", simulation.stt);
    params.set("simulate_llm_provider", simulation.llm);
    params.set("simulate_tts_provider", simulation.tts);
  }
  if (includeAllSimulations) params.set("include_all_simulations", "true");
  const query = params.toString();
  return query ? `?${query}` : "";
}

export async function fetchOverview(filters: ProviderFilters = {}): Promise<Overview> {
  return getJson<Overview>(`/dashboard/overview${filterQuery(filters)}`);
}

export async function fetchLatency(
  filters: ProviderFilters = {}
): Promise<LatencyDashboard> {
  return getJson<LatencyDashboard>(`/metrics/latency${filterQuery(filters)}`);
}

export async function fetchCosts(
  filters: ProviderFilters = {},
  simulation?: SimulationSelection,
  includeAllSimulations = false
): Promise<CostDashboard> {
  return getJson<CostDashboard>(`/metrics/costs${filterQuery(filters, simulation, includeAllSimulations)}`);
}

export async function fetchRequests(filters: ProviderFilters = {}): Promise<RequestRecord[]> {
  return getJson<RequestRecord[]>(`/dashboard/requests${filterQuery(filters)}`);
}

export async function fetchProviders(): Promise<Providers> {
  return getJson<Providers>("/dashboard/providers");
}

export type VoiceRunPayload = {
  audio_duration_seconds: number;
  transcript_hint?: string;
  audio_base64?: string;
  audio_mime_type?: string;
};

export type VoiceRunResponse = {
  request_id: string;
  transcript: string;
  response: string;
  audio_base64?: string;
  audio_mime_type?: string;
};

export async function runSampleRequest(payload: VoiceRunPayload = { audio_duration_seconds: 4.2 }): Promise<VoiceRunResponse> {
  const response = await fetch(`${API_BASE}/voice/run`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  if (!response.ok) {
    throw new Error(`Voice request failed: ${response.status}`);
  }
  return response.json();
}
