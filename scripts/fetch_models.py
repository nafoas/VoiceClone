"""Download the models the project loads (into the Hugging Face and torch caches), so everything then runs offline
(HF_HUB_OFFLINE=1). Run once in a fresh container: python scripts/fetch_models.py   (about 3.7 GB)
  - facebook/wav2vec2-lv-60-espeak-cv-ft: the phoneme recogniser (scripts/listen/diction.py, perc.py, scorecard.py)
  - microsoft/wavlm-base-plus-sv: speaker similarity (perc.py, scorecard.py)
  - audeering/wav2vec2-large-robust-24-ft-age-gender: age and size (perc.py, scorecard.py)
  - hexgrad/Kokoro-82M and its voices: prince_voice/engine.py, scripts/vocalize_ipa.py, scripts/audition.py
  - torchaudio's SQUIM subjective (naturalness, perc.py)
  - spaCy's en_core_web_sm (Kokoro's English front end installs it on first use)"""
import os
os.environ.pop("HF_HUB_OFFLINE", None)
from huggingface_hub import snapshot_download

WANT = {
    "facebook/wav2vec2-lv-60-espeak-cv-ft": ["config.json", "preprocessor_config.json", "special_tokens_map.json",
                                             "tokenizer_config.json", "vocab.json", "pytorch_model.bin"],
    "microsoft/wavlm-base-plus-sv": ["config.json", "preprocessor_config.json", "pytorch_model.bin"],
    "audeering/wav2vec2-large-robust-24-ft-age-gender": ["config.json", "preprocessor_config.json", "vocab.json", "model.safetensors"],
    "hexgrad/Kokoro-82M": ["config.json", "kokoro-v1_0.pth", "voices/*.pt"],
}

if __name__ == "__main__":
    for repo, pats in WANT.items():
        print("got", repo, "->", snapshot_download(repo, allow_patterns=pats), flush=True)
    import torchaudio
    torchaudio.pipelines.SQUIM_SUBJECTIVE.get_model(); print("got SQUIM subjective", flush=True)
    from kokoro import KPipeline
    pipe = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")
    n = sum(len(r.audio) for r in pipe("Hello bun.", voice="af_heart")); print("Kokoro speaks:", n, "samples", flush=True)
    print("ALL MODELS READY", flush=True)
