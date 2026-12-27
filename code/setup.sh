#!/usr/bin/env bash
# One-time box setup: container image + checkpoint (Lambda Stack 24.04, 1x H100)
# The day-one "inkling-2-mini" image has no H100 kernels, so this pins the Dec 25, 2026 nightly by digest.
set -euxo pipefail
mkdir -p ~/work ~/hf
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
sudo docker pull -q vllm/vllm-openai@sha256:fe864df2ede66f8e2e750754a997e610721c567ca73dfc682524ee0fc660eca9 &
P=$!
python3 -m venv ~/dl && ~/dl/bin/pip -q install huggingface_hub datasets
HF_HOME=~/hf ~/dl/bin/python -c "
from huggingface_hub import snapshot_download,HfApi
m='thinkingmachines/TML-d24-varloop-research'
print('REVISION',HfApi().model_info(m).sha); print(snapshot_download(m))" | tee ~/work/revision.txt
wait $P
sudo docker image inspect vllm/vllm-openai@sha256:fe864df2ede66f8e2e750754a997e610721c567ca73dfc682524ee0fc660eca9 --format '{{index .RepoDigests 0}}' | tee ~/work/image.txt
echo SETUP_DONE
