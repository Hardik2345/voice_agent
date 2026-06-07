import GraphicEqIcon from "@mui/icons-material/GraphicEq";
import StopIcon from "@mui/icons-material/Stop";
import { Button, Typography } from "@mui/material";
import { useRef, useState } from "react";

type Props = {
  onComplete: () => Promise<void>;
};

const API_BASE = import.meta.env.VITE_API_BASE ?? "http://localhost:8000";

export default function VoiceStreamer({ onComplete }: Props) {
  const [streaming, setStreaming] = useState(false);
  const [status, setStatus] = useState("");
  const recorderRef = useRef<MediaRecorder | null>(null);
  const socketRef = useRef<WebSocket | null>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const audioPartsRef = useRef<ArrayBuffer[]>([]);
  const audioMimeRef = useRef("audio/wav");
  const playbackChainRef = useRef(Promise.resolve());
  const stopRequestedRef = useRef(false);
  const pendingChunkSendsRef = useRef<Promise<void>[]>([]);

  async function start() {
    cleanup();
    setStatus("Opening stream");
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    const recorder = new MediaRecorder(stream, { mimeType: preferredMimeType() });
    const socket = new WebSocket(`${toWsBase(API_BASE)}/voice/stream`);
    streamRef.current = stream;
    recorderRef.current = recorder;
    socketRef.current = socket;

    socket.onopen = () => {
      socket.send(JSON.stringify({ type: "start", mime_type: recorder.mimeType }));
      recorder.start(250);
      setStatus("Listening");
      setStreaming(true);
    };
    socket.onmessage = (event) => {
      void handleServerEvent(JSON.parse(event.data));
    };
    socket.onerror = () => {
      setStatus("Stream error");
    };
    socket.onclose = () => {
      cleanup();
      void onComplete();
    };
    recorder.ondataavailable = (event) => {
      if (event.data.size === 0 || socket.readyState !== WebSocket.OPEN) return;
      const sendPromise = sendAudioChunk(socket, event.data);
      pendingChunkSendsRef.current.push(sendPromise);
      sendPromise.finally(() => {
        pendingChunkSendsRef.current = pendingChunkSendsRef.current.filter((item) => item !== sendPromise);
      });
    };
    recorder.onstop = async () => {
      await Promise.allSettled(pendingChunkSendsRef.current);
      if (stopRequestedRef.current && socket.readyState === WebSocket.OPEN) {
        socket.send(JSON.stringify({ type: "stop" }));
        setStatus("Processing");
      }
    };
  }

  function stop() {
    stopRequestedRef.current = true;
    setStatus("Stopping");
    if (recorderRef.current?.state === "recording") {
      recorderRef.current.requestData();
      recorderRef.current.stop();
    } else if (socketRef.current?.readyState === WebSocket.OPEN) {
      socketRef.current.send(JSON.stringify({ type: "stop" }));
    }
    setStreaming(false);
  }

  async function handleServerEvent(message: Record<string, string>) {
    if (message.type === "status") {
      setStatus(message.message || "Streaming");
    }
    if (message.type === "stt_partial") {
      setStatus("Transcribing");
    }
    if (message.type === "stt_final") {
      setStatus("Generating response");
    }
    if (message.type === "tts_start") {
      setStatus("Synthesizing speech");
    }
    if (message.type === "audio_chunk") {
      setStatus("Receiving audio");
      audioMimeRef.current = message.mime_type || "audio/wav";
      audioPartsRef.current.push(base64ToArrayBuffer(message.audio_base64));
    }
    if (message.type === "tts_end" && audioPartsRef.current.length) {
      const audioParts = audioPartsRef.current;
      audioPartsRef.current = [];
      playbackChainRef.current = playbackChainRef.current.then(() => playAudio(audioParts, audioMimeRef.current));
    }
    if (message.type === "metrics") {
      setStatus("Complete");
      socketRef.current?.close();
    }
  }

  function cleanup() {
    if (socketRef.current?.readyState === WebSocket.OPEN || socketRef.current?.readyState === WebSocket.CONNECTING) {
      socketRef.current.close();
    }
    streamRef.current?.getTracks().forEach((track) => track.stop());
    recorderRef.current = null;
    socketRef.current = null;
    streamRef.current = null;
    stopRequestedRef.current = false;
    pendingChunkSendsRef.current = [];
    setStreaming(false);
  }

  return (
    <div className="stream-control">
      <Button
        variant={streaming ? "outlined" : "contained"}
        size="small"
        startIcon={streaming ? <StopIcon /> : <GraphicEqIcon />}
        onClick={streaming ? stop : start}
      >
        {streaming ? "Stop stream" : "Stream"}
      </Button>
      {status && (
        <Typography variant="caption" color="text.secondary">
          {status}
        </Typography>
      )}
    </div>
  );
}

async function sendAudioChunk(socket: WebSocket, blob: Blob) {
  const audioBase64 = await blobToBase64(blob);
  if (socket.readyState !== WebSocket.OPEN) return;
  socket.send(
    JSON.stringify({
      type: "audio_chunk",
      audio_base64: audioBase64
    })
  );
}

function preferredMimeType() {
  if (MediaRecorder.isTypeSupported("audio/webm;codecs=opus")) return "audio/webm;codecs=opus";
  if (MediaRecorder.isTypeSupported("audio/webm")) return "audio/webm";
  return "";
}

function toWsBase(httpBase: string) {
  return httpBase.replace(/^http/, "ws");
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

function base64ToArrayBuffer(value: string) {
  const binary = atob(value);
  const bytes = new Uint8Array(binary.length);
  for (let index = 0; index < binary.length; index += 1) {
    bytes[index] = binary.charCodeAt(index);
  }
  return bytes.buffer;
}

function playAudio(parts: ArrayBuffer[], mimeType: string) {
  return new Promise<void>((resolve) => {
    const url = URL.createObjectURL(new Blob(parts, { type: mimeType }));
    const audio = new Audio(url);
    audio.onended = () => {
      URL.revokeObjectURL(url);
      resolve();
    };
    audio.onerror = () => {
      URL.revokeObjectURL(url);
      resolve();
    };
    void audio.play();
  });
}
