# Reproduce the microphone experiment

Install speech.txt with pip and run `python train_audio.py`. The speech check also runs this experiment on a GitHub push marked [voice-data] and [models]. It streams the start of each archive. Allow for network use and CPU inference.

Speech source — Conneau et al., [FLEURS](https://huggingface.co/datasets/google/fleurs), [paper](https://arxiv.org/abs/2205.12446), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We rescale speech and add synthetic low gain, clipping and noise. The repository does not redistribute recordings.

For each of Telugu, Hindi and English, the first 200 usable train recordings each yield four variants. Logistic regression predicts reference gain versus artificial degradation from loudness, dynamic range and clipping. The first 50 usable test recordings per language yield four variants each. Matrix rows are actual degraded and reference, columns are predicted degraded and reference. Variants share source speech. No human listening scores are implied.

Separately, frozen Whisper tiny processes the first eight test clips per language. Word error rate divides total word edits by reference words, using NFC, lowercase and letter, mark or number tokens. Read speech is different from spontaneous navigation. This small diagnostic cannot estimate reliability across devices. The classifier evaluates input quality only. Whisper weights remain unchanged.
