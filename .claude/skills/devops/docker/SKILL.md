---
name: docker
description: "Build and verify small least-privilege Docker images for predictable local and release behavior."
category: devops
tags: [docker, containers, images, dockerfile, compose, deployment, devops]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: "1.1.0"
created: 2026-09-20
updated: 2026-12-30
author: ssrjkk
---
# Docker Images & Runtime

## When to Use

Use Docker to package reproducible application files and runtime dependencies, not to make unsafe code trusted. This sample serves only the synthetic `public` directory and publishes the port on loopback.

## Quick Start

Save as `Dockerfile`, create the fixture and build from its directory. Use Docker Engine or Desktop with a working daemon; pulling the base image may require Internet. The demo uses a readable release tag; for reviewed immutable releases pin a digest and automate updates.

## Examples

<!-- devops-contract-smoke -->
```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY --chown=10001:10001 public/ /app/public/
USER 10001:10001
EXPOSE 8080
CMD ["python", "-m", "http.server", "8080", "--bind", "0.0.0.0", "--directory", "/app/public"]
```

```bash
mkdir -p public
printf 'fixture OK\n' > public/index.html
docker build -t catalog-fixture .
docker run --rm -p 127.0.0.1:8080:8080 catalog-fixture
# In a second terminal: curl --fail http://127.0.0.1:8080/
```

## Step-by-Step

Keep a small build context and exclude credentials through `.dockerignore`. Use exec-form CMD, explicit WORKDIR and a non-root user when compatible. Use BuildKit secrets for authorized build-time credentials; do not bake secrets into layers, ARGs or environment metadata.

Before sharing the image, inspect its configured user and entrypoint using `docker image inspect catalog-fixture` and run the fixture on a fresh container. Record the base-image digest used, the resulting image ID and the HTTP status. A port collision is a host problem: choose a different loopback host port, not a different container port. For a release, test with the intended runtime restrictions (read-only filesystem, dropped capabilities and resource limits) in an isolated environment; grant writable mounts only where the application needs them.

## Validation

Check HTTP body and process identity using an approved local container. A linter can check Dockerfile syntax and common pitfalls, but cannot demonstrate daemon behavior, mounts, kernel isolation or network reachability.

## Limits and Troubleshooting

If the container stops immediately, inspect its exit status and logs before changing CMD. Avoid broad pruning as troubleshooting: first identify the intended image/container. Python’s demo HTTP server is not a production web server.

## Build checks

- Keep editable application files separate from the generated image.
- Ensure `EXPOSE` matches the process port; that instruction does not publish a port by itself.
- Loopback publishing restricts host access; inside the container the process listens on its container interfaces.
- After changing the base image, repeat lint, build and the HTTP smoke request with the same fixture.
- Remove only this exercise's temporary container and image when finished.

## References

- [Dockerfile reference](https://docs.docker.com/reference/dockerfile/)
- [Build best practices](https://docs.docker.com/build/building/best-practices/)
- [Port publishing](https://docs.docker.com/engine/network/port-publishing/)
