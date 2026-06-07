import { Box, Stack, Typography } from "@mui/material";
import type { LatencySummary, Overview } from "../../types/api";

type Props = {
  overview: Overview;
  summaries: Record<string, LatencySummary>;
};

type Stage = {
  key: "stt" | "llm" | "tts";
  label: string;
  value: number;
  color: string;
};

type Milestone = {
  key: string;
  label: string;
  value: number;
  color: string;
  displayValue?: number;
  note?: string;
};

const STAGE_META = {
  stt: { label: "STT", color: "#1565c0" },
  llm: { label: "LLM", color: "#2e7d32" },
  tts: { label: "TTS", color: "#c62828" }
} as const;

function formatMs(value: number): string {
  if (value >= 1000) return `${(value / 1000).toFixed(2)}s`;
  return `${value.toFixed(0)}ms`;
}

function percent(value: number, total: number): string {
  if (!total) return "0%";
  return `${Math.round((value / total) * 100)}%`;
}

export default function PipelineLatencyChart({ overview, summaries }: Props) {
  const hasAfterStopMetrics = overview.average_first_audio_after_user_stop_ms > 0;
  const stages: Stage[] = (["stt", "llm", "tts"] as const).map((key) => ({
    key,
    label: STAGE_META[key].label,
    color: STAGE_META[key].color,
    value: summaries[key]?.avg_ms ?? 0
  }));
  const stageTotal = stages.reduce((sum, stage) => sum + stage.value, 0);
  const total = summaries.e2e?.avg_ms ?? stageTotal;
  const p95 = summaries.e2e?.p95_ms ?? 0;
  const firstAudioTotal = hasAfterStopMetrics
    ? overview.average_first_audio_after_user_stop_ms
    : overview.average_first_audio_ms;
  const firstAudioP95 = hasAfterStopMetrics
    ? overview.p95_first_audio_after_user_stop_ms
    : overview.p95_first_audio_ms;
  const completionAfterStop = overview.average_completion_after_user_stop_ms;
  const p95CompletionAfterStop = overview.p95_completion_after_user_stop_ms;
  const milestones: Milestone[] = [
    {
      key: "user-stops-speaking",
      label: "User stops speaking",
      value: 0,
      color: "#4b5563",
      displayValue: overview.average_user_stopped_speaking_ms,
      note: "capture duration"
    },
    {
      key: "stt-final",
      label: "STT final",
      value: hasAfterStopMetrics ? overview.average_stt_final_after_user_stop_ms : overview.average_stt_final_ms,
      color: STAGE_META.stt.color
    },
    {
      key: "llm-first-token",
      label: "LLM first token",
      value: hasAfterStopMetrics
        ? overview.average_llm_first_token_after_user_stop_ms
        : overview.average_llm_first_token_ms,
      color: STAGE_META.llm.color
    },
    {
      key: "tts-first-byte",
      label: "TTS first byte",
      value: hasAfterStopMetrics
        ? overview.average_tts_first_audio_byte_after_user_stop_ms
        : overview.average_tts_first_audio_byte_ms,
      color: STAGE_META.tts.color
    },
    {
      key: "first-audio",
      label: "First audio",
      value: firstAudioTotal,
      color: "#5d4037"
    }
  ].filter((milestone) => milestone.key === "user-stops-speaking" || milestone.value > 0);

  if (!total) {
    return (
      <Box className="pipeline-empty">
        <Typography variant="body2" color="text.secondary">
          Run a sample request to populate pipeline latency.
        </Typography>
      </Box>
    );
  }

  return (
    <Stack spacing={2}>
      <div className="pipeline-summary">
        <div>
          <Typography variant="body2" color="text.secondary">
            Average completion
          </Typography>
          <Typography variant="h5">{formatMs(total)}</Typography>
        </div>
        <div>
          <Typography variant="body2" color="text.secondary">
            P95 completion
          </Typography>
          <Typography variant="h5">{formatMs(p95)}</Typography>
        </div>
      </div>
      <div className="pipeline-stack" aria-label="Average pipeline latency breakdown">
        {stages.map((stage) => (
          <div
            className="pipeline-segment"
            key={stage.key}
            style={{
              background: stage.color,
              flexBasis: `${total ? (stage.value / total) * 100 : 0}%`
            }}
            title={`${stage.label}: ${formatMs(stage.value)} (${percent(stage.value, total)})`}
          >
            <span>{stage.label}</span>
            <strong>{formatMs(stage.value)}</strong>
          </div>
        ))}
      </div>
      <div className="pipeline-stages">
        {stages.map((stage) => (
          <div className="pipeline-stage" key={stage.key}>
            <span className="stage-swatch" style={{ background: stage.color }} />
            <span>{stage.label}</span>
            <strong>{percent(stage.value, total)}</strong>
          </div>
        ))}
      </div>
      <div className="first-audio-path">
        <div className="first-audio-header">
          <div>
            <Typography variant="body2" color="text.secondary">
              After user stops speaking
            </Typography>
            <Typography variant="subtitle1">{formatMs(firstAudioTotal)} avg to first audio</Typography>
          </div>
          <Typography variant="body2" color="text.secondary">
            P95 {formatMs(firstAudioP95)}
          </Typography>
        </div>
        {hasAfterStopMetrics && (
          <div className="after-stop-summary">
            <div>
              <Typography variant="body2" color="text.secondary">
                Average completion
              </Typography>
              <Typography variant="h6">{formatMs(completionAfterStop)}</Typography>
            </div>
            <div>
              <Typography variant="body2" color="text.secondary">
                P95 completion
              </Typography>
              <Typography variant="h6">{formatMs(p95CompletionAfterStop)}</Typography>
            </div>
          </div>
        )}
        {milestones.length ? (
          <div className="milestone-list">
            {milestones.map((milestone) => (
              <div className="milestone-row" key={milestone.key}>
                <span>{milestone.label}</span>
                <div className="milestone-track">
                  <div
                    className="milestone-fill"
                    style={{
                      background: milestone.color,
                      width: `${firstAudioTotal ? Math.min(100, (milestone.value / firstAudioTotal) * 100) : 0}%`
                    }}
                  />
                </div>
                <strong>
                  {formatMs(milestone.displayValue ?? milestone.value)}
                  {milestone.note ? ` ${milestone.note}` : ""}
                </strong>
              </div>
            ))}
          </div>
        ) : (
          <Typography variant="body2" color="text.secondary">
            Stream a request to populate first-audio milestones.
          </Typography>
        )}
      </div>
    </Stack>
  );
}
