package main

import (
    "net/http"
    "os/exec"
)

func handler(w http.ResponseWriter, r *http.Request) {
    userInput := r.URL.Query().Get("hook")
    cmd := exec.Command("/bin/sh", "-c", userInput)
    _ = cmd.Run()
    w.WriteHeader(http.StatusAccepted)
}

func main() {
    http.HandleFunc("/hook", handler)
    _ = http.ListenAndServe(":8080", nil)
}
