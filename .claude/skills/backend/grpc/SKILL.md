---
name: grpc
description: "Build and verify typed gRPC services with Python and protobuf, including unary calls, server streaming, and status errors."
category: backend
tags: [grpc, protobuf, rpc, microservices, streaming, schema, backend]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-26
updated: 2026-12-13
author: ssrjkk
---
# gRPC

> Build a typed RPC contract and prove it works over a local connection.

## Quick Start
Use a clean directory and Python 3.12. Install the matching runtime and
code generator into an isolated environment. On Windows, use WSL or invoke
the virtual environment’s Python directly.

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install "grpcio==1.86.0" "grpcio-tools==1.86.0"
```

## When to Use
- Typed calls between controlled services or different programming languages.
- Request/response, bounded streams, or an established streaming contract.
- When clients can use HTTP/2 and versioned generated bindings.
- Prefer a simple HTTP API if browser, cache or infrastructure constraints
  make a separate gRPC transport a poor fit.

## Best Practices

### Contract compatibility
- Keep field numbers stable, reserve removed field numbers and names, and
  assess type changes against protobuf compatibility rules.
- Put breaking contracts in a new package or service version. Review what
  existing clients do with unknown fields.
- Define error statuses and streaming completion in the contract, not just
  the happy path.

### Lifecycle and operations
- Set a deadline at the caller and pass the remaining budget downstream.
- Long-running server work must observe cancellation; a client deadline does
  not automatically stop application work.
- Retry only explicitly safe operations with a bounded policy. A failing
  transport does not prove the operation never ran.
- Use TLS and independently verify authentication and authorization in a
  real deployment. Do not export the unauthenticated lab listener.

## Dependencies
The sample uses Python, grpcio, protobuf (resolved by the tools package),
and a matching grpcio-tools compiler. It does not require a standalone
protoc or another language toolchain.

```bash
python -m grpc_tools.protoc --version
```

## Examples
Save the schema as `greeting.proto`:

```proto
syntax = "proto3";
package greeting.v1;

service Greeter {
  rpc Greet (GreetingRequest) returns (GreetingReply);
  rpc Stream (GreetingRequest) returns (stream GreetingReply);
}
message GreetingRequest {
  string name = 1;
}
message GreetingReply {
  string text = 1;
}
```

Generate bindings in the same directory:

```bash
python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. greeting.proto
```

Save the Python block as `demo.py`. It starts a real server on a dynamic
loopback port, exercises both calls, closes the client channel and stops
the server.

```python
from concurrent.futures import ThreadPoolExecutor

import grpc
import greeting_pb2 as pb
import greeting_pb2_grpc as rpc


class Greeter(rpc.GreeterServicer):
    def Greet(self, request, context):
        name = request.name.strip()
        if not name:
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, "name required")
        return pb.GreetingReply(text=f"Hello {name}")

    def Stream(self, request, context):
        reply = self.Greet(request, context)
        for i in range(2):
            if not context.is_active():
                return
            yield pb.GreetingReply(text=f"{reply.text} #{i}")


def expect_status(expected, call):
    try:
        call()
    except grpc.RpcError as error:
        assert error.code() == expected, error.code()
    else:
        raise AssertionError(f"expected {expected}")


def main():
    with ThreadPoolExecutor(max_workers=2) as pool:
        server = grpc.server(pool)
        rpc.add_GreeterServicer_to_server(Greeter(), server)
        port = server.add_insecure_port("127.0.0.1:0")
        server.start()
        try:
            with grpc.insecure_channel(f"127.0.0.1:{port}") as channel:
                grpc.channel_ready_future(channel).result(timeout=5)
                stub = rpc.GreeterStub(channel)
                request = pb.GreetingRequest(name="Ada")
                assert stub.Greet(request, timeout=2).text == "Hello Ada"
                assert [r.text for r in stub.Stream(request, timeout=2)] == [
                    "Hello Ada #0", "Hello Ada #1",
                ]
                expect_status(
                    grpc.StatusCode.INVALID_ARGUMENT,
                    lambda: stub.Greet(pb.GreetingRequest(), timeout=2),
                )
        finally:
            server.stop(grace=0).wait(timeout=5)
    print("unary, stream, invalid_argument: OK")


if __name__ == "__main__":
    main()
```

```bash
python demo.py
```

## Step-by-Step
1. Define messages, RPC shape, and error semantics before generating code.
2. Generate bindings using the versioned compiler.
3. Implement the service and register it on the server.
4. Exercise unary success, full stream consumption, and a rejected request.
5. Add credentials, cancellation and observability tests before deployment.

## Validation
- The example prints `unary, stream, invalid_argument: OK`.
- Unary returns one value; streaming returns two ordered values.
- Missing names return `INVALID_ARGUMENT` over the RPC transport.
- The test checks actual local protocol behavior, not TLS, reconnection,
  deadlines expiring, multi-language interoperability or throughput.

## Troubleshooting
- Import error: regenerate both binding files from the project directory.
- Deadline exceeded: inspect the end-to-end budget before raising it.
- Unimplemented: confirm the service name and server registration.
- References: [Python basics](https://grpc.io/docs/languages/python/basics/),
  [deadlines](https://grpc.io/docs/guides/deadlines/),
  [protobuf best practices](https://protobuf.dev/best-practices/dos-donts/).
