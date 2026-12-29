# Slow work and files

One event loop serves the page, the state and every handler. While Python computes in a handler, also an `async` one, the page is frozen. Move slow work to a thread:

```python
from trame.app import asynchronous

def load(self, name: str) -> None:                  # the click handler returns at once
    asynchronous.create_task(self._load(name))      # logs exceptions, unlike asyncio's own

async def _load(self, name: str) -> None:
    with self.state:
        self.state.is_loading = True
    try:
        model = await asyncio.to_thread(read_model, name)   # no state or VTK scene in there
        self.show(model)
    finally:
        with self.state:
            self.state.is_loading = False
```

- Catch what a user can cause and put a message in state. An exception in a handler only reaches the server's log.
- A second click starts a second task: disable the button while `is_loading`, or ignore results that are no longer wanted.
- For progress, let the thread write to a plain attribute and a task copy it to state a few times a second.
- `server.controller.on_server_ready.add_task(function)` runs an `async def function(**_)` once the server runs; it gets the whole state as keywords.

## Upload

```python
html.Input(type='file', change=(self.receive, '[$event.target.files]'))

async def receive(self, files: list[dict]) -> None:
    content: bytes = files[0]['content']      # also 'name', 'size' and 'type'
```

The name and the content come from the user: don't use the name as a path, and check the size. A message from the browser has a limit, in bytes: the environment variable `WSLINK_MAX_AUTHENTICATED_MSG_SIZE`.

## Download

```python
def build_file(self) -> bytes:
    return server.protocol.addAttachment(content)      # bytes

name = server.trigger_name(self.build_file)
v3.VBtn('Save', click=f"utils.download('data.csv', trigger('{name}'), 'text/csv')")
```
