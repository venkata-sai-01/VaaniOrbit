# VaaniOrbit Action-1 experiment

[Training run](https://github.com/venkata-sai-01/VaaniOrbit/actions/runs/51514337295) · [Adapter and evaluation JSON](https://github.com/venkata-sai-01/VaaniOrbit/actions/runs/51514337295/artifacts/17739076607) · [Base model](https://huggingface.co/HuggingFaceTB/SmolVLM-256M-Instruct)

GitHub Actions artifacts require sign-in and expire. The experiment updated 460,800 LoRA parameters on 32 two-button layouts on CPU. It used synthetic images and labels only. Before and after training, the model answered 6 of 8 vertical layout questions correctly. The sample is too small to establish real-world performance. No adapter is loaded by the desktop controller.

## Reproduce the experiment

Use Python 3.12 in a separate environment. Install CPU torch 2.7.1 and torchvision 0.22.1, then install tune.txt. Run the following commands from the repository.

```sh
python tune_action.py --steps 32
python action_lab.py generated
python evaluate_actions.py generated
```

Training renders its own examples in memory. The other commands independently create and check a larger corpus in a new directory. Reserve at least 1 GB for generated data and additional space for dependencies and model weights. Keep generated files outside commits.

| Generated examples | Scope |
| --- | --- |
| 100,000 synthetic screens | Two labeled buttons, bounding boxes and one pointer or typing annotation per image |
| 50,000 text commands | 30,000 English, 10,000 Telugu and 10,000 Hindi template combinations. No voice recordings |
| 10,000 simulated routines | Type a test string, click a label and check for a result |
| 20,000 error records | Four repeated failure categories with case IDs |

The replay verified parsing on 50,000 strings, completed 10,000 simulated routines and stopped before clicking in all 20,000 injected failures. The simulator supplies labels directly. It does not evaluate perception, speech, timing or real app behavior. The text labels use the same normalizer as generation, so this is a consistency test. Use separate devices, applications, speakers and unseen tasks for an independent benchmark.

## Local performance

Run `python bench.py` in the desktop environment. Add `--qwen` for the local planning test or `--audio sample.wav --language te` with a short recording you have permission to process. Review first-run, median and p95 timings. Use Watch OCR for observed capture FPS. The target is 30–60 FPS, below 100 ms for detection, mouse response and emergency stop, below 500 ms for transcription and below 1 second for planning. The goal is over 90% completion on independent desktop tasks. None of these targets is certified. Offline use requires previously downloaded models and dependencies. Browser speech may use an online service.
