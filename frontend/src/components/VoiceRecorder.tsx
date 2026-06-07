import MicIcon from "@mui/icons-material/Mic";
import StopIcon from "@mui/icons-material/Stop";
import { Button } from "@mui/material";
import { useRef, useState } from "react";
import { runSampleRequest } from "../services/api";

type Props = {
  onComplete: () => Promise<void>;
};

export default function VoiceRecorder({ onComplete }: Props) {
  const [recording, setRecording] = useState(false);
  const recorderRef = useRef<MediaRecorder | null>(null);
  const startedAtRef = useRef(0);
  const chunksRef = useRef<BlobPart[]>([]);

  async function start() {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    const recorder = new MediaRecorder(stream);
    chunksRef.current = [];
    startedAtRef.current = performance.now();
    recorder.ondataavailable = (event) => {
      if (event.data.size > 0) chunksRef.current.push(event.data);
    };
    recorder.onstop = async () => {
      const blob = new Blob(chunksRef.current, { type: recorder.mimeType || "audio/webm" });
      const duration = Math.max(0.1, (performance.now() - startedAtRef.current) / 1000);
      const audio_base64 = await blobToBase64(blob);
      const result = await runSampleRequest({
        audio_duration_seconds: duration,
        audio_base64,
        audio_mime_type: blob.type
      });
      playAudio(result.audio_base64, result.audio_mime_type);
      stream.getTracks().forEach((track) => track.stop());
      await onComplete();
    };
    recorderRef.current = recorder;
    recorder.start();
    setRecording(true);
  }

  function stop() {
    recorderRef.current?.stop();
    setRecording(false);
  }

  return (
    <Button
      variant={recording ? "outlined" : "contained"}
      size="small"
      startIcon={recording ? <StopIcon /> : <MicIcon />}
      onClick={recording ? stop : start}
    >
      {recording ? "Stop" : "Record"}
    </Button>
  );
}

function blobToBase64(blob: Blob): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onloadend = () => {
      const value = String(reader.result);
      resolve(value.includes(",") ? value.split(",")[1] : value);
    };
    reader.onerror = () => reject(reader.error);
    reader.readAsDataURL(blob);
  });
}

function playAudio(audioBase64?: string, mimeType = "audio/wav") {
  if (!audioBase64) return;
  const audio = new Audio(`data:${mimeType};base64,${audioBase64}`);
  void audio.play();
}
