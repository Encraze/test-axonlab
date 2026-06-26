import * as SpeechSDK from "microsoft-cognitiveservices-speech-sdk";

import { getSpeechToken } from "./api";

async function makeConfig(): Promise<SpeechSDK.SpeechConfig> {
  const { token, region } = await getSpeechToken();
  const cfg = SpeechSDK.SpeechConfig.fromAuthorizationToken(token, region);
  cfg.speechRecognitionLanguage = "en-US";
  cfg.speechSynthesisVoiceName = "en-US-JennyNeural";
  // Auto-finalize a turn after ~2.5s of trailing silence.
  cfg.setProperty(SpeechSDK.PropertyId.Speech_SegmentationSilenceTimeoutMs, "2500");
  return cfg;
}

export async function speak(text: string): Promise<void> {
  const cfg = await makeConfig();
  const synth = new SpeechSDK.SpeechSynthesizer(cfg);
  return new Promise((resolve, reject) => {
    synth.speakTextAsync(
      text,
      () => {
        synth.close();
        resolve();
      },
      (e) => {
        synth.close();
        reject(e);
      }
    );
  });
}

let activeRecognizer: SpeechSDK.SpeechRecognizer | null = null;

export async function listenOnce(opts?: { onPartial?: (t: string) => void }): Promise<string> {
  const cfg = await makeConfig();
  const audio = SpeechSDK.AudioConfig.fromDefaultMicrophoneInput();
  const recognizer = new SpeechSDK.SpeechRecognizer(cfg, audio);
  activeRecognizer = recognizer;
  const segments: string[] = [];

  const cleanup = () =>
    recognizer.stopContinuousRecognitionAsync(() => {
      recognizer.close();
      activeRecognizer = null;
    });

  return new Promise((resolve, reject) => {
    recognizer.recognizing = (_s, e) => {
      const live = [...segments, e.result.text].join(" ");
      opts?.onPartial?.(live);
    };
    recognizer.recognized = (_s, e) => {
      if (e.result.reason === SpeechSDK.ResultReason.RecognizedSpeech && e.result.text) {
        segments.push(e.result.text);
        opts?.onPartial?.(segments.join(" "));
      }
    };
    recognizer.canceled = (_s, e) => {
      cleanup();
      if (e.reason === SpeechSDK.CancellationReason.Error) {
        reject(new Error(e.errorDetails));
      } else {
        resolve(segments.join(" "));
      }
    };
    recognizer.sessionStopped = () => {
      cleanup();
      resolve(segments.join(" "));
    };
    recognizer.startContinuousRecognitionAsync();
  });
}

export function cancelListening(): void {
  activeRecognizer?.stopContinuousRecognitionAsync();
}
