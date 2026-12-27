#!/usr/bin/env bash
# run a python command inside the vLLM container:  ./dk.sh run.py eval --passes 3
IMG=$(cat ~/work/image_tag 2>/dev/null || echo vllm/vllm-openai@sha256:fe864df2ede66f8e2e750754a997e610721c567ca73dfc682524ee0fc660eca9)
exec sudo docker run --rm --gpus all --ipc=host -v ~/work:/work -v ~/hf:/root/.cache/huggingface \
  -v ~/cache/fi:/root/.cache/flashinfer -v ~/cache/vllm:/root/.cache/vllm -w /work \
  -e IOT_DIR=/work --entrypoint python3 $IMG "$@"
