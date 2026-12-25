# Reproduce the microphone experiment

Install speech.txt with pip and run `python train_audio.py`. The speech check also runs this experiment on a GitHub push marked [voice-data] and [models]. It streams the start of each archive. Allow for network use and CPU inference.

Speech source — Conneau et al., [FLEURS](https://huggingface.co/datasets/google/fleurs), [paper](https://arxiv.org/abs/2205.12446), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We rescale speech and add synthetic low gain, clipping and noise. The repository does not redistribute recordings.

For each of Telugu, Hindi and English, the first 200 usable train recordings each yield four variants. Logistic regression predicts reference gain versus artificial degradation from loudness, dynamic range and clipping. The first 50 usable test recordings per language yield four variants each. Matrix rows are actual degraded and reference, columns are predicted degraded and reference. Variants share source speech. No human listening scores are implied.

Separately, frozen Whisper tiny processes the first eight test clips per language. Word error rate divides total word edits by reference words, using NFC, lowercase and letter, mark or number tokens. Read speech is different from spontaneous navigation. This small diagnostic cannot estimate reliability across devices. The classifier evaluates input quality only. Whisper weights remain unchanged.

## Measured results · Chrome 1.2

[Training run 48](https://github.com/venkata-sai-01/VaaniOrbit/actions/runs/51811934691) used 600 source recordings and 2,400 training examples. The shipped [coefficients](quality.js) come from this run.

| Language | Degraded detected | Reference accepted | Whisper tiny word edits / words | Word error rate |
|---|---:|---:|---:|---:|
| Telugu | 150/150 | 45/50 | 197/116 | 169.8% |
| Hindi | 148/150 | 42/50 | 282/208 | 135.6% |
| English | 150/150 | 43/50 | 20/156 | 12.8% |

The classifier got 578/600 synthetic test variants right (96.3%). Its mistakes included rejecting 20 reference examples. The UI also uses conservative threshold warnings for silence, low level and clipping. Neither number measures live Chrome voice accuracy. Browser recognition is separate from desktop Whisper. Whisper tiny struggled with Hindi and Telugu. Insertions can push word error rates above 100%. Prefer typed input if previews are wrong. No field reliability guarantee.
