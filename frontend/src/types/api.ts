export type Overview = {
  total_requests: number;
  success_rate: number;
  average_latency_ms: number;
  p95_latency_ms: number;
  average_first_audio_ms: number;
  p95_first_audio_ms: number;
  average_stt_final_ms: number;
  average_llm_first_token_ms: number;
  average_tts_first_audio_byte_ms: number;
  average_user_stopped_speaking_ms: number;
  p95_user_stopped_speaking_ms: number;
  average_first_audio_after_user_stop_ms: number;
  p95_first_audio_after_user_stop_ms: number;
  average_stt_final_after_user_stop_ms: number;
  average_llm_first_token_after_user_stop_ms: number;
  average_tts_first_audio_byte_after_user_stop_ms: number;
  average_completion_after_user_stop_ms: number;
  p95_completion_after_user_stop_ms: number;
  average_stt_stage_after_user_stop_ms: number;
  average_llm_stage_after_user_stop_ms: number;
  average_tts_stage_after_user_stop_ms: number;
  average_cost_usd: number;
  total_cost_usd: number;
};

export type LatencyPoint = {
  request_id: string;
  timestamp: string;
  stt_ms: number;
  llm_ms: number;
  tts_ms: number;
  e2e_ms: number;
};

export type LatencySummary = {
  avg_ms: number;
  max_ms: number;
  p50_ms: number;
  p95_ms: number;
  p99_ms: number;
};

export type LatencyDashboard = {
  series: LatencyPoint[];
  summaries: Record<string, LatencySummary>;
};

export type RequestRecord = {
  request_id: string;
  timestamp: string;
  transcript: string;
  response: string;
  stt_provider: string;
  llm_provider: string;
  tts_provider: string;
  usage: {
    audio_duration_seconds: number;
    input_tokens: number;
    output_tokens: number;
    tts_characters: number;
  };
  latency_metrics: {
    stt_ms: number;
    llm_ms: number;
    tts_ms: number;
    e2e_ms: number;
  };
  cost_metrics: {
    stt_usd: number;
    llm_usd: number;
    tts_usd: number;
    total_usd: number;
  };
};

export type CostDashboard = {
  actual_total_usd: number;
  by_request: Array<{
    request_id: string;
    timestamp: string;
    stt_usd: number;
    llm_usd: number;
    tts_usd: number;
    total_usd: number;
  }>;
  simulation: {
    stt: Record<string, number>;
    llm: Record<string, number>;
    tts: Record<string, number>;
    bundles: Record<string, number>;
  };
  selected_simulation: {
    stt_provider: string;
    llm_provider: string;
    tts_provider: string;
    cost: number;
  };
};

export type ProviderFilters = {
  stt_provider?: string;
  llm_provider?: string;
  tts_provider?: string;
};

export type Providers = {
  stt: string[];
  llm: string[];
  tts: string[];
};

export type SimulationSelection = {
  stt: string;
  llm: string;
  tts: string;
};
