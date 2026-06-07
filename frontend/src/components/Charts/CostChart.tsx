import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

type Props = {
  data: Array<{ request_id: string; stt_usd: number; llm_usd: number; tts_usd: number }>;
};

export default function CostChart({ data }: Props) {
  return (
    <ResponsiveContainer width="100%" height={320}>
      <BarChart data={data}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="request_id" hide />
        <YAxis width={78} />
        <Tooltip />
        <Bar dataKey="stt_usd" stackId="cost" fill="#1565c0" />
        <Bar dataKey="llm_usd" stackId="cost" fill="#2e7d32" />
        <Bar dataKey="tts_usd" stackId="cost" fill="#c62828" />
      </BarChart>
    </ResponsiveContainer>
  );
}

