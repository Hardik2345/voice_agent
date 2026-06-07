import { FormControl, InputLabel, MenuItem, Select } from "@mui/material";
import type { ProviderFilters, Providers } from "../../types/api";

type Props = {
  filters: ProviderFilters;
  providers: Providers;
  onChange: (filters: ProviderFilters) => void;
};

export default function ProviderFilterBar({ filters, providers, onChange }: Props) {
  function update(key: keyof ProviderFilters, value: string) {
    onChange({ ...filters, [key]: value || undefined });
  }

  return (
    <div className="provider-filters">
      <FormControl size="small">
        <InputLabel id="stt-provider-label">STT</InputLabel>
        <Select
          labelId="stt-provider-label"
          label="STT"
          value={filters.stt_provider ?? ""}
          onChange={(event) => update("stt_provider", event.target.value)}
        >
          <MenuItem value="">All STT</MenuItem>
          {providers.stt.map((provider) => (
            <MenuItem value={provider} key={provider}>
              {provider}
            </MenuItem>
          ))}
        </Select>
      </FormControl>
      <FormControl size="small">
        <InputLabel id="llm-provider-label">LLM</InputLabel>
        <Select
          labelId="llm-provider-label"
          label="LLM"
          value={filters.llm_provider ?? ""}
          onChange={(event) => update("llm_provider", event.target.value)}
        >
          <MenuItem value="">All LLM</MenuItem>
          {providers.llm.map((provider) => (
            <MenuItem value={provider} key={provider}>
              {provider}
            </MenuItem>
          ))}
        </Select>
      </FormControl>
      <FormControl size="small">
        <InputLabel id="tts-provider-label">TTS</InputLabel>
        <Select
          labelId="tts-provider-label"
          label="TTS"
          value={filters.tts_provider ?? ""}
          onChange={(event) => update("tts_provider", event.target.value)}
        >
          <MenuItem value="">All TTS</MenuItem>
          {providers.tts.map((provider) => (
            <MenuItem value={provider} key={provider}>
              {provider}
            </MenuItem>
          ))}
        </Select>
      </FormControl>
    </div>
  );
}
