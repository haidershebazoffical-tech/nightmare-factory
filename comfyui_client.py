"""Optional ComfyUI API integration (no third-party dependencies).

Export a ComfyUI workflow using "Save (API Format)" and set:
COMFYUI_URL, COMFYUI_WORKFLOW, COMFYUI_POSITIVE_NODE, COMFYUI_NEGATIVE_NODE.
The selected nodes must expose a text input named "text".
"""

import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path


class ComfyUIError(RuntimeError):
    """Raised when ComfyUI cannot accept or complete a generation job."""


def _request_json(url, payload=None, timeout=30):
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except Exception as error:
        raise ComfyUIError(f"ComfyUI request failed: {error}") from error


def load_workflow(path):
    with Path(path).open("r", encoding="utf-8") as file:
        workflow = json.load(file)
    if not isinstance(workflow, dict) or not workflow:
        raise ComfyUIError("The ComfyUI API workflow must be a non-empty object.")
    return workflow


def build_workflow(template, positive_prompt, negative_prompt,
                   positive_node, negative_node):
    workflow = json.loads(json.dumps(template))
    for node_id, prompt, label in (
        (positive_node, positive_prompt, "positive"),
        (negative_node, negative_prompt, "negative"),
    ):
        node = workflow.get(str(node_id))
        if not isinstance(node, dict):
            raise ComfyUIError(f"Missing {label} prompt node: {node_id}")
        inputs = node.get("inputs")
        if not isinstance(inputs, dict) or "text" not in inputs:
            raise ComfyUIError(
                f"Node {node_id} must have a text input named 'text'."
            )
        inputs["text"] = prompt
    return workflow


def queue_image(prompt, negative_prompt, output_dir, *,
                base_url=None, workflow_path=None, positive_node=None,
                negative_node=None, timeout_seconds=300, poll_seconds=2):
    """Queue one image and download the first completed output."""
    base_url = (base_url or os.getenv("COMFYUI_URL", "")).rstrip("/")
    workflow_path = workflow_path or os.getenv("COMFYUI_WORKFLOW")
    positive_node = positive_node or os.getenv("COMFYUI_POSITIVE_NODE")
    negative_node = negative_node or os.getenv("COMFYUI_NEGATIVE_NODE")
    if not all((base_url, workflow_path, positive_node, negative_node)):
        raise ComfyUIError(
            "Configure COMFYUI_URL, COMFYUI_WORKFLOW, "
            "COMFYUI_POSITIVE_NODE and COMFYUI_NEGATIVE_NODE."
        )

    workflow = build_workflow(
        load_workflow(workflow_path), prompt, negative_prompt,
        positive_node, negative_node,
    )
    queued = _request_json(base_url + "/prompt", {"prompt": workflow})
    prompt_id = queued.get("prompt_id")
    if not prompt_id:
        raise ComfyUIError(f"ComfyUI did not return a prompt_id: {queued}")

    deadline = time.monotonic() + timeout_seconds
    while time.monotonic() < deadline:
        history = _request_json(
            base_url + "/history/" + urllib.parse.quote(prompt_id)
        )
        job = history.get(prompt_id, {})
        outputs = job.get("outputs", {})
        for node_output in outputs.values():
            for item in node_output.get("images", []):
                query = urllib.parse.urlencode({
                    "filename": item["filename"],
                    "subfolder": item.get("subfolder", ""),
                    "type": item.get("type", "output"),
                })
                image_url = base_url + "/view?" + query
                request = urllib.request.Request(image_url)
                with urllib.request.urlopen(request, timeout=60) as response:
                    image_bytes = response.read()
                if not image_bytes:
                    raise ComfyUIError("ComfyUI returned an empty image.")
                destination = Path(output_dir)
                destination.mkdir(parents=True, exist_ok=True)
                path = destination / f"{prompt_id}.png"
                path.write_bytes(image_bytes)
                return path
        time.sleep(poll_seconds)

    raise ComfyUIError(
        f"Timed out waiting for ComfyUI job {prompt_id}."
    )
