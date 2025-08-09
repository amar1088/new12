import http.server
import socketserver
import threading
import os
import time
from typing import List


class MyHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"Local server running. Use the console for message output.\n")


def execute_server() -> None:
    port_str = os.getenv("PORT", "4000")
    try:
        port = int(port_str)
    except ValueError:
        port = 4000

    with socketserver.TCPServer(("", port), MyHandler) as httpd:
        print(f"Server running at http://localhost:{port}")
        httpd.serve_forever()


def read_lines_file(path: str) -> List[str]:
    if not os.path.isfile(path):
        return []
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return [line.rstrip("\n") for line in f]


def ensure_default_files() -> None:
    # Optional: path to the text file containing messages
    if not os.path.isfile("file.txt"):
        with open("file.txt", "w", encoding="utf-8") as f:
            f.write("messages.txt\n")

    # Create a default messages file if missing
    default_messages_path = read_lines_file("file.txt")[0] if read_lines_file("file.txt") else "messages.txt"
    if not os.path.isfile(default_messages_path):
        with open(default_messages_path, "w", encoding="utf-8") as f:
            f.write("Hello there!\n")
            f.write("This is a sample message line.\n")
            f.write("You can edit messages.txt to change what gets printed.\n")

    # Optional: a prefix file to prepend to each line
    if not os.path.isfile("prefix.txt"):
        with open("prefix.txt", "w", encoding="utf-8") as f:
            f.write("INFO")

    # Optional: interval in seconds between lines
    if not os.path.isfile("time.txt"):
        with open("time.txt", "w", encoding="utf-8") as f:
            f.write("1")


def send_messages() -> None:
    ensure_default_files()

    # Resolve message file path
    file_path_lines = read_lines_file("file.txt")
    messages_path = file_path_lines[0] if file_path_lines else "messages.txt"

    # Load messages
    messages = read_lines_file(messages_path)
    if not messages:
        print(f"No messages found in {messages_path}. Add lines to the file and restart.")
        return

    # Load prefix
    prefix_lines = read_lines_file("prefix.txt")
    prefix = prefix_lines[0] if prefix_lines else "INFO"

    # Load interval
    interval_seconds = 1
    time_lines = read_lines_file("time.txt")
    if time_lines:
        try:
            interval_seconds = max(0, int(time_lines[0]))
        except ValueError:
            interval_seconds = 1

    print("Starting message output loop. Press Ctrl+C to stop.")

    try:
        while True:
            for index, message in enumerate(messages, start=1):
                current_time = time.strftime("%Y-%m-%d %I:%M:%S %p")
                print(f"[{current_time}] {prefix}: {message}")
                time.sleep(interval_seconds)
    except KeyboardInterrupt:
        print("\nStopping message output.")


def main() -> None:
    server_thread = threading.Thread(target=execute_server, daemon=True)
    server_thread.start()

    send_messages()


if __name__ == "__main__":
    main()