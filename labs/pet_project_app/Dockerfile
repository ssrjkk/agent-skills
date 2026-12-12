FROM golang:1.26-alpine AS build
WORKDIR /src
COPY main.go .
RUN mkdir /out && CGO_ENABLED=0 go build -trimpath -o /out/backend-api main.go

FROM scratch
COPY --from=build /out/backend-api /backend-api
USER 65532:65532
EXPOSE 8080
ENTRYPOINT ["/backend-api"]
