# Bonus evidence audit

The rubric awards bonus points only for work that has runnable code or commands, measured results, and an explanation. This file records which bonus paths have evidence in this checkout.

| Rubric item | Status | Evidence / next step |
|---|---|---|
| YOLOX setup (+2) | Not completed | No YOLOX source, weights, or reproducible setup run is present. Requires the actual upstream source and model files. |
| YOLOX optimization (+2) | Not completed | No baseline/optimized inference timings or bottleneck profile. |
| ONNX/TensorRT export (+2) | Not completed | No YOLOX export or output-difference measurement. |
| Gloo all-reduce (+2) | Not completed; script prepared | The local PyTorch 2.8 CPU build reports Gloo support, but process-group setup fails on this Windows host: hostname selection resolves to an unavailable virtual address (`kubernetes.docker.internal`, WinSock 10049), while forcing the active Wi-Fi interface returns `unsupported gloo device`. No timing/result file was produced. The script can be rerun on a Linux or Colab runtime with Gloo enabled: `python submission/bonus/gloo_allreduce.py`. |
| Ray or Python 3.14t (+1) | Not completed | Laptop is Python 3.13.2 and Ray is not installed; no comparison data is available. |
| Local GPU driver/CUDA/PyTorch setup (+1) | Not completed | The GPU evidence is from a remote Linux Tesla T4 environment; the Windows laptop's recorded environment has no PyTorch GPU stack. |

No bonus points are claimed without the corresponding run evidence. The Gloo item needs a supported Linux/Colab runtime; importing PyTorch now succeeds in Miniconda, but this Windows build cannot initialize its Gloo transport here.
