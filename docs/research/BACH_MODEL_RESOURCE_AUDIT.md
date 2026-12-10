# M32 resource audit

The checkpoint is already cached at
`~/.cache/huggingface/hub/models--Qwen--Qwen3-32B/snapshots/9216db5781bf21249d130ec9da846c4624c16137`.
Seventeen safetensor shards total 65,524,328,560 bytes. Their content hashes were
independently checked offline; see `BACH_TARGET_IDENTITY_AUDIT.md`. The cache uses
symlinks and shared deduplicated storage, so a plain `du` on the model directory
understates the checkpoint's logical size and is not an estimate of reclaimable space.
The earlier approval and successful download receipt are saved in the workspace.
The [revision-specific Qwen model card](https://huggingface.co/Qwen/Qwen3-32B/blob/9216db5781bf21249d130ec9da846c4624c16137/README.md)
labels the model Apache-2.0.

At audit time the workspace filesystem reported 101 GiB available at 98% use. This
is filesystem capacity, not an independently verified user quota or a reserve for
future campaigns. Q1/Q2 records identify four NVIDIA L40S devices, each about 45 GiB,
with TP=4, one server, context 32768 and 16 sequences; one Q1 sample recorded about
36 GiB used per device. Cleanup records report no remaining owned GPU processes.
Current GPU availability could not be checked: `nvidia-smi` cannot communicate
with a driver in this environment. Historical resource measurements are not a
concurrency qualification. No download, re-freeze or GPU inference occurred here.
