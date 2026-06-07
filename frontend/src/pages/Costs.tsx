import { Alert, FormControl, InputLabel, MenuItem, Paper, Select, Stack, Typography } from "@mui/material";
import { useCallback, useMemo, useState } from "react";
import CostChart from "../components/Charts/CostChart";
import RefreshButton from "../components/Filters/RefreshButton";
import { useApi } from "../hooks/useApi";
import { fetchCosts } from "../services/api";
import type { ProviderFilters, Providers, SimulationSelection } from "../types/api";

export default function Costs({ filters, providers }: { filters: ProviderFilters; providers: Providers }) {
  const [selection, setSelection] = useState<SimulationSelection>({
    stt: "deepgram",
    llm: "gpt4o_mini",
    tts: "cartesia"
  });
  const loadCosts = useCallback(() => fetchCosts(filters, selection), [filters, selection]);
  const { data, error, reload } = useApi(loadCosts, {
    actual_total_usd: 0,
    by_request: [],
    simulation: { stt: {}, llm: {}, tts: {}, bundles: {} },
    selected_simulation: {
      stt_provider: selection.stt,
      llm_provider: selection.llm,
      tts_provider: selection.tts,
      cost: 0
    }
  });
  const bundleKey = `${data.selected_simulation.stt_provider}+${data.selected_simulation.llm_provider}+${data.selected_simulation.tts_provider}`;
  const availableProviders = useMemo(
    () => ({
      stt: providers.stt.length ? providers.stt : [selection.stt],
      llm: providers.llm.length ? providers.llm : [selection.llm],
      tts: providers.tts.length ? providers.tts : [selection.tts]
    }),
    [providers, selection.llm, selection.stt, selection.tts]
  );

  function updateSelection(key: keyof SimulationSelection, value: string) {
    setSelection((current) => ({ ...current, [key]: value }));
  }

  return (
    <Stack spacing={2}>
      <div className="section-header">
        <Typography variant="h6">Costs</Typography>
        <RefreshButton onClick={reload} />
      </div>
      {error && <Alert severity="error">{error}</Alert>}
      <Paper className="panel">
        <CostChart data={data.by_request} />
      </Paper>
      <Paper className="panel">
        <div className="section-header simulation-header">
          <div>
            <Typography variant="subtitle1">Provider cost simulation</Typography>
            <Typography variant="body2" color="text.secondary">
              Estimated cost for the selected provider stack using the usage records currently in scope.
            </Typography>
          </div>
          <div className="simulation-selects">
            <FormControl size="small">
              <InputLabel id="simulate-stt-label">STT</InputLabel>
              <Select
                labelId="simulate-stt-label"
                label="STT"
                value={selection.stt}
                onChange={(event) => updateSelection("stt", event.target.value)}
              >
                {availableProviders.stt.map((provider) => (
                  <MenuItem value={provider} key={provider}>
                    {provider}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
            <FormControl size="small">
              <InputLabel id="simulate-llm-label">LLM</InputLabel>
              <Select
                labelId="simulate-llm-label"
                label="LLM"
                value={selection.llm}
                onChange={(event) => updateSelection("llm", event.target.value)}
              >
                {availableProviders.llm.map((provider) => (
                  <MenuItem value={provider} key={provider}>
                    {provider}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
            <FormControl size="small">
              <InputLabel id="simulate-tts-label">TTS</InputLabel>
              <Select
                labelId="simulate-tts-label"
                label="TTS"
                value={selection.tts}
                onChange={(event) => updateSelection("tts", event.target.value)}
              >
                {availableProviders.tts.map((provider) => (
                  <MenuItem value={provider} key={provider}>
                    {provider}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          </div>
        </div>
        <div className="simulation-result">
          <span>{bundleKey}</span>
          <strong>${data.selected_simulation.cost.toFixed(6)}</strong>
        </div>
      </Paper>
    </Stack>
  );
}
