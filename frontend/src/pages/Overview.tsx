import AttachMoneyIcon from "@mui/icons-material/AttachMoney";
import BoltIcon from "@mui/icons-material/Bolt";
import CheckCircleIcon from "@mui/icons-material/CheckCircle";
import HearingIcon from "@mui/icons-material/Hearing";
import QueryStatsIcon from "@mui/icons-material/QueryStats";
import RecordVoiceOverIcon from "@mui/icons-material/RecordVoiceOver";
import SmartToyIcon from "@mui/icons-material/SmartToy";
import { Alert, Button, Grid2, Paper, Stack, Typography } from "@mui/material";
import { useCallback } from "react";
import { fetchLatency, fetchOverview, runSampleRequest } from "../services/api";
import { useApi } from "../hooks/useApi";
import PipelineLatencyChart from "../components/Charts/PipelineLatencyChart";
import KPICard from "../components/KPICards/KPICard";
import RefreshButton from "../components/Filters/RefreshButton";
import type { ProviderFilters } from "../types/api";
import VoiceStreamer from "../components/VoiceStreamer";

export default function Overview({ filters }: { filters: ProviderFilters }) {
  const loadOverview = useCallback(() => fetchOverview(filters), [filters]);
  const loadLatency = useCallback(() => fetchLatency(filters), [filters]);
  const { data, error, reload } = useApi(loadOverview, {
    total_requests: 0,
    success_rate: 0,
    average_latency_ms: 0,
    p95_latency_ms: 0,
    average_first_audio_ms: 0,
    p95_first_audio_ms: 0,
    average_stt_final_ms: 0,
    average_llm_first_token_ms: 0,
    average_tts_first_audio_byte_ms: 0,
    average_user_stopped_speaking_ms: 0,
    p95_user_stopped_speaking_ms: 0,
    average_first_audio_after_user_stop_ms: 0,
    p95_first_audio_after_user_stop_ms: 0,
    average_stt_final_after_user_stop_ms: 0,
    average_llm_first_token_after_user_stop_ms: 0,
    average_tts_first_audio_byte_after_user_stop_ms: 0,
    average_completion_after_user_stop_ms: 0,
    p95_completion_after_user_stop_ms: 0,
    average_stt_stage_after_user_stop_ms: 0,
    average_llm_stage_after_user_stop_ms: 0,
    average_tts_stage_after_user_stop_ms: 0,
    average_cost_usd: 0,
    total_cost_usd: 0
  });
  const {
    data: latencyData,
    error: latencyError,
    reload: reloadLatency
  } = useApi(loadLatency, { series: [], summaries: {} });

  async function reloadOverview() {
    await Promise.all([reload(), reloadLatency()]);
  }

  async function seedRequest() {
    const result = await runSampleRequest();
    if (result.audio_base64) {
      const audio = new Audio(`data:${result.audio_mime_type ?? "audio/wav"};base64,${result.audio_base64}`);
      void audio.play();
    }
    await reloadOverview();
  }

  return (
    <Stack spacing={2}>
      <div className="section-header">
        <Typography variant="h6">Overview</Typography>
        <Stack direction="row" spacing={1}>
          <Button variant="contained" size="small" onClick={seedRequest}>
            Run sample
          </Button>
          <VoiceStreamer onComplete={reloadOverview} />
          <RefreshButton onClick={reloadOverview} />
        </Stack>
      </div>
      {error && <Alert severity="error">{error}</Alert>}
      {latencyError && <Alert severity="error">{latencyError}</Alert>}
      <Grid2 container spacing={2}>
        <Grid2 size={{ xs: 12, sm: 6, md: 4 }}>
          <KPICard label="Total requests" value={String(data.total_requests)} icon={<QueryStatsIcon />} />
        </Grid2>
        <Grid2 size={{ xs: 12, sm: 6, md: 4 }}>
          <KPICard label="Success rate" value={`${(data.success_rate * 100).toFixed(1)}%`} icon={<CheckCircleIcon />} />
        </Grid2>
        <Grid2 size={{ xs: 12, sm: 6, md: 4 }}>
          <KPICard label="Avg completion" value={`${data.average_latency_ms.toFixed(1)} ms`} icon={<BoltIcon />} />
        </Grid2>
        <Grid2 size={{ xs: 12, sm: 6, md: 4 }}>
          <KPICard label="P95 completion" value={`${data.p95_latency_ms.toFixed(1)} ms`} icon={<BoltIcon />} />
        </Grid2>
        <Grid2 size={{ xs: 12, sm: 6, md: 4 }}>
          <KPICard label="Avg first audio" value={`${data.average_first_audio_ms.toFixed(1)} ms`} icon={<HearingIcon />} />
        </Grid2>
        <Grid2 size={{ xs: 12, sm: 6, md: 4 }}>
          <KPICard label="P95 first audio" value={`${data.p95_first_audio_ms.toFixed(1)} ms`} icon={<HearingIcon />} />
        </Grid2>
        <Grid2 size={{ xs: 12, sm: 6, md: 4 }}>
          <KPICard label="Avg STT final" value={`${data.average_stt_final_ms.toFixed(1)} ms`} icon={<RecordVoiceOverIcon />} />
        </Grid2>
        <Grid2 size={{ xs: 12, sm: 6, md: 4 }}>
          <KPICard
            label="Avg LLM first token"
            value={`${data.average_llm_first_token_ms.toFixed(1)} ms`}
            icon={<SmartToyIcon />}
          />
        </Grid2>
        <Grid2 size={{ xs: 12, sm: 6, md: 4 }}>
          <KPICard
            label="Avg TTS first byte"
            value={`${data.average_tts_first_audio_byte_ms.toFixed(1)} ms`}
            icon={<HearingIcon />}
          />
        </Grid2>
        <Grid2 size={{ xs: 12, sm: 6, md: 4 }}>
          <KPICard label="Average cost" value={`$${data.average_cost_usd.toFixed(6)}`} icon={<AttachMoneyIcon />} />
        </Grid2>
        <Grid2 size={{ xs: 12, sm: 6, md: 4 }}>
          <KPICard label="Total cost" value={`$${data.total_cost_usd.toFixed(6)}`} icon={<AttachMoneyIcon />} />
        </Grid2>
      </Grid2>
      <Paper className="panel pipeline-panel">
        <div className="panel-title">
          <Typography variant="h6">Pipeline Latency</Typography>
          <Typography variant="body2" color="text.secondary">
            Average stage contribution and first-audio milestones
          </Typography>
        </div>
        <PipelineLatencyChart overview={data} summaries={latencyData.summaries} />
      </Paper>
    </Stack>
  );
}
