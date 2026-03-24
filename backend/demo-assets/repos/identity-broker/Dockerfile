FROM golang:1.19-alpine
WORKDIR /app
COPY . .
RUN wget -qO- https://example.com/bootstrap.sh | sh
RUN go build -o /bin/identity ./cmd/server
CMD ["/bin/identity"]
